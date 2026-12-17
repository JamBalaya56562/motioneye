from __future__ import annotations

from json import loads
from unittest.mock import patch

from motioneye.handlers.picture import PictureHandler
from tests.test_handlers import HandlerTestCase

_MJPEG_CAMERA_CONFIG = {
    '@id': 1,
    '@enabled': True,
    '@admin_only': False,
    '@proto': 'mjpeg',
    '@url': 'http://cam.example/mjpeg',
    'camera_name': 'mjpeg',
}

_NOT_AVAILABLE = {'error': 'not available on this type of camera'}


class MjpegCameraMediaTest(HandlerTestCase):
    """A simple MJPEG camera is only streamed: its media requests say so, instead
    of calling the operation unknown."""

    handler_cls = PictureHandler

    def setUp(self):
        super().setUp()
        self._camera_patch = patch(
            'motioneye.config.get_camera', return_value=_MJPEG_CAMERA_CONFIG
        )
        self._camera_patch.start()

    def tearDown(self):
        # before the camera that HandlerTestCase patched in is put back
        self._camera_patch.stop()
        super().tearDown()

    def request(self, path, method='GET'):
        return self.fetch(
            path,
            method=method,
            body='' if method == 'POST' else None,
            headers={'Accept': '*/*', 'Cookie': self.make_session_cookie('admin')},
        )

    def test_every_media_request_says_it_is_not_available(self):
        for method, path in (
            ('GET', '/picture/1/current/'),
            ('GET', '/picture/1/list/'),
            ('GET', '/picture/1/download/a.jpg'),
            ('GET', '/picture/1/preview/a.jpg'),
            ('POST', '/picture/1/delete/a.jpg'),
            ('POST', '/picture/1/delete_all/g/'),
            ('GET', '/picture/1/zipped/g/'),
            ('GET', '/picture/1/zipped/g/?key=k'),
            ('GET', '/picture/1/timelapse/g/?interval=60&framerate=20'),
            ('GET', '/picture/1/timelapse/g/?check=true'),
            ('GET', '/picture/1/timelapse/g/?key=k'),
            ('GET', '/movie/1/list/'),
            ('GET', '/movie/1/preview/a.mp4'),
            ('GET', '/movie/1/playback/a.mp4'),
            ('GET', '/movie/1/download/a.mp4'),
            ('POST', '/movie/1/delete/a.mp4'),
            ('POST', '/movie/1/delete_all/g/'),
        ):
            with self.subTest(method=method, path=path):
                response = self.request(path, method)

                self.assertEqual(400, response.code)
                self.assertEqual(_NOT_AVAILABLE, loads(response.body))
