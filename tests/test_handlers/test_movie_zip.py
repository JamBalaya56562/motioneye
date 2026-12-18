from __future__ import annotations

from io import BytesIO
from json import loads
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch
from zipfile import ZipFile

from motioneye import mediafiles
from motioneye.handlers.picture import PictureHandler
from motioneye.utils import CommonExternalResponse
from tests.test_handlers import (
    _FAKE_CAMERA_CONFIG,
    HandlerTestCase,
    RemoteCameraTestCase,
)

_HEADERS = {'Accept': '*/*'}


class LocalMovieZipTest(HandlerTestCase):
    """The movies of a group come as a zip, as its pictures do."""

    handler_cls = PictureHandler

    def setUp(self):
        super().setUp()
        self._tmp = TemporaryDirectory()
        group = Path(self._tmp.name, '2026-12-18')
        group.mkdir()
        group.joinpath('10-20-30.mp4').write_bytes(b'movie')
        group.joinpath('10-20-30.jpg').write_bytes(b'picture')
        self._movie_zip_patches = [
            patch(
                'motioneye.config.get_camera',
                return_value={**_FAKE_CAMERA_CONFIG, 'target_dir': self._tmp.name},
            ),
            patch.dict(mediafiles._prepared_files, clear=True),
        ]
        for p in self._movie_zip_patches:
            p.start()

    def tearDown(self):
        # before the camera that HandlerTestCase patched in is put back
        for p in reversed(self._movie_zip_patches):
            p.stop()
        self._tmp.cleanup()
        super().tearDown()

    def zipped(self, media_type):
        headers = {**_HEADERS, 'Cookie': self.make_session_cookie('admin')}
        path = f'/{media_type}/1/zipped/2026-12-18/'
        key = loads(self.fetch(path, headers=headers).body)['key']
        response = self.fetch(f'{path}?key={key}', headers=headers)
        self.assertEqual(200, response.code)
        self.assertEqual('application/zip', response.headers['Content-Type'])
        return ZipFile(BytesIO(response.body)).namelist()

    def test_the_movies_of_a_group_are_zipped(self):
        self.assertEqual(['2026-12-18/10-20-30.mp4'], self.zipped('movie'))

    def test_the_pictures_of_a_group_are_still_zipped_alone(self):
        self.assertEqual(['2026-12-18/10-20-30.jpg'], self.zipped('picture'))

    def test_it_is_refused_as_a_link_as_the_picture_zip_is(self):
        response = self.fetch(
            '/movie/1/zipped/2026-12-18/',
            headers={
                'Accept': 'text/html',
                'Cookie': self.make_session_cookie('admin'),
            },
        )

        self.assertEqual(403, response.code)


class RemoteMovieZipTest(RemoteCameraTestCase):
    """Through a hub, the remote motionEye is asked for the movies."""

    handler_cls = PictureHandler

    def test_the_remote_zips_the_movies(self):
        make = AsyncMock(return_value=CommonExternalResponse(result={'key': 'k'}))
        with patch('motioneye.remote.make_zipped_content', make):
            response = self.fetch(
                '/movie/1/zipped/2026-12-18/',
                headers={**_HEADERS, 'Cookie': self.make_session_cookie('admin')},
            )

        self.assertEqual({'key': 'k'}, loads(response.body))
        self.assertEqual('movie', make.call_args.kwargs['media_type'])

    def test_the_zip_is_fetched_from_the_movies_of_the_remote(self):
        answer = CommonExternalResponse(
            result={
                'data': b'zip',
                'content_type': 'application/zip',
                'content_disposition': 'attachment; filename=a.zip',
            }
        )
        get = AsyncMock(return_value=answer)
        with patch('motioneye.remote.get_zipped_content', get):
            response = self.fetch(
                '/movie/1/zipped/2026-12-18/?key=k',
                headers={**_HEADERS, 'Cookie': self.make_session_cookie('admin')},
            )

        self.assertEqual(b'zip', response.body)
        self.assertEqual('movie', get.call_args.kwargs['media_type'])
