# This file is part of motionEye.
#
# motionEye is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import os
import tempfile
import threading
import unittest
from collections import deque
from unittest.mock import MagicMock, patch

from tornado.testing import AsyncTestCase, gen_test

from motioneye import tasks, uploadservices


class TestUploadRetry(unittest.TestCase):
    """A failed upload is tried again later (#708)."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.now = 1000.0
        self.service = MagicMock()
        self.camera = {
            'target_dir': self.folder,
            '@upload_enabled': True,
            '@upload_service': 'ftp',
            '@clean_uploaded': False,
        }
        self.scheduled = []
        for patcher in (
            patch.object(uploadservices, '_retries', deque()),
            patch.object(uploadservices, '_retry_delay', 60),
            patch.object(uploadservices, '_retry_scheduled', False),
            patch.object(uploadservices, 'monotonic', lambda: self.now),
            patch.object(uploadservices, '_get_service', return_value=self.service),
            patch('motioneye.config.get_camera_ids', return_value=[1]),
            patch('motioneye.config.get_camera', return_value=self.camera),
            patch(
                'motioneye.tasks.add_from_task',
                side_effect=lambda delay, func: self.scheduled.append((delay, func)),
            ),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _upload(self, name='a.mp4', **kwargs):
        path = os.path.join(self.folder, name)
        with open(path, 'w'):
            pass
        uploadservices.upload_media_file(1, 'cam', self.folder, 'ftp', path, **kwargs)
        return path

    def _run_scheduled(self):
        # only one retry waits at any time
        ((delay, func),) = self.scheduled
        self.scheduled.clear()
        self.now += delay
        func()
        return delay

    def _uploaded(self):
        names = [
            os.path.basename(c.args[1]) for c in self.service.upload_file.mock_calls
        ]
        self.service.upload_file.reset_mock()
        return names

    def test_nothing_is_scheduled_after_a_successful_upload(self):
        self._upload()
        self.assertEqual([], self.scheduled)

    def test_waits_longer_while_the_service_fails(self):
        self.service.upload_file.side_effect = OSError('no network')
        self._upload()
        delays = [self._run_scheduled() for _ in range(6)]
        self.assertEqual([60, 120, 240, 480, 900, 900], delays)

    def test_sends_all_that_wait_once_the_service_answers(self):
        self.service.upload_file.side_effect = OSError('no network')
        for name in ('a.mp4', 'b.mp4', 'c.mp4'):
            self._upload(name)
        self._uploaded()
        self.service.upload_file.side_effect = None

        delays = [self._run_scheduled() for _ in range(3)]

        self.assertEqual([60, 0, 0], delays)
        self.assertEqual(['a.mp4', 'b.mp4', 'c.mp4'], self._uploaded())
        self.assertEqual([], self.scheduled)
        self.assertEqual(60, uploadservices._retry_delay)

    def test_a_file_that_keeps_failing_does_not_hold_up_the_others(self):
        self.service.upload_file.side_effect = OSError('no network')
        self._upload('bad.mp4')
        self._upload('good.mp4')
        self._uploaded()

        def upload_file(target_dir, filename, camera_name):
            if filename.endswith('bad.mp4'):
                raise OSError('refused')

        self.service.upload_file.side_effect = upload_file
        self._run_scheduled()
        self._run_scheduled()
        self.assertEqual(['bad.mp4', 'good.mp4'], self._uploaded())

    def test_gives_up_after_a_day(self):
        self.service.upload_file.side_effect = OSError('no network')
        self._upload()
        self.now += 86400
        self._run_scheduled()
        self.assertEqual([], self.scheduled)

    def test_no_retry_for_a_file_that_is_gone_or_too_large(self):
        self.service.upload_file.side_effect = uploadservices.FileTooLargeError()
        self._upload()
        self.assertEqual([], self.scheduled)

        def upload_file(target_dir, filename, camera_name):
            os.remove(filename)
            raise RuntimeError('failed to open file')

        self.service.upload_file.side_effect = upload_file
        self._upload()
        self.assertEqual([], self.scheduled)

    def test_drops_what_is_no_longer_wanted(self):
        cases = {
            'uploads turned off': lambda p: self.camera.update(
                {'@upload_enabled': False}
            ),
            'other service': lambda p: self.camera.update({'@upload_service': 's3'}),
            'file removed': os.remove,
        }
        original = dict(self.camera)
        for name, change in cases.items():
            with self.subTest(name):
                self.camera.update(original)
                self.service.upload_file.side_effect = OSError('no network')
                path = self._upload()
                self._uploaded()
                change(path)
                self._run_scheduled()
                self.assertEqual([], self._uploaded())
                self.assertEqual([], self.scheduled)

    def test_drops_the_files_of_a_removed_camera(self):
        self.service.upload_file.side_effect = OSError('no network')
        self._upload()
        self._uploaded()
        with patch('motioneye.config.get_camera_ids', return_value=[2]):
            self._run_scheduled()
        self.assertEqual([], self._uploaded())

    def test_removes_the_local_file_by_the_current_setting(self):
        for before, now in ((True, False), (False, True)):
            with self.subTest(before=before, now=now):
                self.service.upload_file.side_effect = OSError('no network')
                self._upload(clean_uploaded=before)
                self.camera['@clean_uploaded'] = now
                self.service.upload_file.side_effect = None
                with patch('motioneye.mediafiles.del_media_content') as delete:
                    self._run_scheduled()
                self.assertEqual(now, delete.called)

    def test_the_number_of_waiting_files_is_limited(self):
        self.service.upload_file.side_effect = OSError('no network')
        with patch.object(uploadservices, '_MAX_RETRIES', 1):
            self._upload('a.mp4')
            with self.assertLogs(level='ERROR') as logs:
                self._upload('b.mp4')
        self.assertEqual(1, len(uploadservices._retries))
        self.assertIn('not trying to upload', logs.output[-1])


class TestAddFromTask(AsyncTestCase):
    @gen_test
    async def test_a_task_adds_another_at_the_task_limit(self):
        done = threading.Event()
        threads = []

        def second():
            threads.append(threading.current_thread())
            done.set()

        def first():
            threads.append(threading.current_thread())
            tasks.add_from_task(0, second)

        with patch.object(tasks, '_', str, create=True):
            tasks.start()
            try:
                tasks.add(0, first)
                with patch.object(tasks, '_MAX_TASKS', 0):
                    await self.io_loop.run_in_executor(None, done.wait, 5)
            finally:
                tasks.stop()

        self.assertEqual(2, len(threads))
        self.assertIs(threads[0], threads[1])
        self.assertIsNot(threading.main_thread(), threads[0])
