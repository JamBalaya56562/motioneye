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
import socket
import threading
import time
import unittest
from unittest.mock import patch

from motioneye import uploadservices


class _Server:
    """An HTTP server for one request that reads its body slowly, or never answers."""

    def __init__(self, rate=None, answers=True):
        self._rate = rate
        self._answers = answers
        self.body = bytearray()  # grows in place, bytes would be copied each time
        self._done = threading.Event()
        self._socket = socket.create_server(('127.0.0.1', 0))
        # little may wait in buffers, so that the client notices the slow reading
        self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 16384)
        self.url = f'http://127.0.0.1:{self._socket.getsockname()[1]}/'
        self._thread = threading.Thread(target=self._serve)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._done.set()
        self._thread.join()
        self._socket.close()

    def _serve(self):
        conn, _ = self._socket.accept()
        with conn:
            head = b''
            while b'\r\n\r\n' not in head:
                head += conn.recv(4096)
            head, _, body = head.partition(b'\r\n\r\n')
            self.body += body
            if not self._answers:
                self._done.wait(10)
                return

            length = next(
                int(line.split(b':')[1])
                for line in head.split(b'\r\n')
                if line.lower().startswith(b'content-length:')
            )
            while len(self.body) < length:
                data = conn.recv(65536)
                if not data:
                    return
                self.body += data
                time.sleep(len(data) / self._rate)
            conn.sendall(b'HTTP/1.1 201 Created\r\nContent-Length: 0\r\n\r\n')


class TestUploadTimeout(unittest.TestCase):
    """An upload fails when nothing moves any more, not when it takes long."""

    def _services(self):
        webdav = uploadservices.Webdav('1')
        webdav.load({'username': 'cam', 'password': 'pw'})
        yield webdav, lambda url, body: webdav._request(url, 'PUT', body)

        for cls in (uploadservices.Dropbox, uploadservices.GoogleDrive):
            service = cls('1')
            service.load({'credentials': {'access_token': 'token'}})
            yield service, service._request

    def test_a_request_without_an_answer_fails(self):
        timeout = patch.object(uploadservices, '_STALL_TIMEOUT', 0.3)
        for service, request in self._services():
            with self.subTest(service.NAME), _Server(answers=False) as server, timeout:
                started = time.monotonic()
                # URLError is an OSError too
                with self.assertRaises(OSError):
                    request(server.url, b'data')
                self.assertLess(time.monotonic() - started, 5)

    def test_an_upload_may_take_longer_than_the_timeout(self):
        body = os.urandom(12_000_000)
        timeout = patch.object(uploadservices, '_STALL_TIMEOUT', 1)
        for service, request in self._services():
            with self.subTest(service.NAME), _Server(rate=6e6) as server, timeout:
                started = time.monotonic()
                request(server.url, body)
                self.assertGreater(time.monotonic() - started, 1)
                self.assertEqual(body, server.body)
