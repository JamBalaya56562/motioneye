from __future__ import annotations

from json import loads
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from motioneye.handlers.picture import PictureHandler
from tests.test_handlers import _FAKE_CAMERA_CONFIG, HandlerTestCase


class DeleteUngroupedTest(HandlerTestCase):
    """A hub asks for the ungrouped files as the group `ungrouped`: they were
    deleted, but the answer was an error, as the folder `ungrouped` was then
    looked for."""

    handler_cls = PictureHandler

    def setUp(self):
        super().setUp()
        self._tmp = TemporaryDirectory()
        self.target = Path(self._tmp.name)
        self._camera_patch = patch(
            'motioneye.config.get_camera',
            return_value={**_FAKE_CAMERA_CONFIG, 'target_dir': self._tmp.name},
        )
        self._camera_patch.start()
        for name in ('a.jpg', 'a.mp4', '2026-12-13/b.jpg', '2026-12-13/b.mp4'):
            path = self.target / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b'data')

    def tearDown(self):
        self._camera_patch.stop()
        self._tmp.cleanup()
        super().tearDown()

    def _delete(self, path):
        return self.fetch(
            path,
            method='POST',
            body='',
            headers={'Cookie': self.make_session_cookie('admin')},
        )

    def test_ungrouped_pictures(self):
        response = self._delete('/picture/1/delete_all/ungrouped/')

        self.assertEqual({}, loads(response.body))
        self.assertFalse((self.target / 'a.jpg').exists())
        self.assertTrue((self.target / 'a.mp4').exists())
        self.assertTrue((self.target / '2026-12-13/b.jpg').exists())

    def test_ungrouped_movies(self):
        response = self._delete('/movie/1/delete_all/ungrouped/')

        self.assertEqual({}, loads(response.body))
        self.assertFalse((self.target / 'a.mp4').exists())
        self.assertTrue((self.target / 'a.jpg').exists())
        self.assertTrue((self.target / '2026-12-13/b.mp4').exists())

    def test_the_target_dir_is_kept(self):
        (self.target / 'a.mp4').unlink()

        response = self._delete('/picture/1/delete_all/ungrouped/')

        self.assertEqual({}, loads(response.body))
        self.assertTrue(self.target.is_dir())

    def test_a_group_as_the_ui_asks_for_it(self):
        response = self._delete('/picture/1/delete_all/2026-12-13/')

        self.assertEqual({}, loads(response.body))
        self.assertFalse((self.target / '2026-12-13/b.jpg').exists())
        self.assertTrue((self.target / 'a.jpg').exists())
