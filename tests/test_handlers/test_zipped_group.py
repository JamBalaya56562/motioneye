from __future__ import annotations

from json import loads
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

from motioneye import mediafiles
from motioneye.handlers.picture import PictureHandler
from tests.test_handlers import _FAKE_CAMERA_CONFIG, HandlerTestCase


class ZippedGroupTest(HandlerTestCase):
    """Zipping a group that the camera does not have says so, instead of giving
    the key of an empty zip."""

    handler_cls = PictureHandler

    def setUp(self):
        super().setUp()
        self._tmp = TemporaryDirectory()
        Path(self._tmp.name, '2026-12-18').mkdir()
        self._zip_patches = [
            patch(
                'motioneye.config.get_camera',
                return_value={**_FAKE_CAMERA_CONFIG, 'target_dir': self._tmp.name},
            ),
            patch.object(
                mediafiles, 'get_zipped_content', AsyncMock(return_value=b'zip')
            ),
            patch.dict(mediafiles._prepared_files, clear=True),
        ]
        for p in self._zip_patches:
            p.start()

    def tearDown(self):
        # before the camera that HandlerTestCase patched in is put back
        for p in reversed(self._zip_patches):
            p.stop()
        self._tmp.cleanup()
        super().tearDown()

    def zip_group(self, group):
        return self.fetch(
            f'/picture/1/zipped/{group}/',
            headers={'Accept': '*/*', 'Cookie': self.make_session_cookie('admin')},
        )

    def test_a_group_that_does_not_exist_is_an_error(self):
        response = self.zip_group('2026-12-17')

        self.assertEqual(200, response.code)
        self.assertEqual({'error': 'no such group'}, loads(response.body))
        mediafiles.get_zipped_content.assert_not_called()

    def test_a_group_that_exists_gets_a_key(self):
        response = self.zip_group('2026-12-18')

        self.assertIn('key', loads(response.body))

    def test_the_files_outside_any_folder_get_a_key_as_a_hub_asks_for_them(self):
        response = self.zip_group('ungrouped')

        self.assertIn('key', loads(response.body))
