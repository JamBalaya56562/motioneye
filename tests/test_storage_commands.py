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

from motioneye import config
from tests.test_unparsable_commands import _Case

_HOOK = "/usr/bin/meyectl webhook 'GET' 'https://x.example/'"


class StorageCommandsTest(_Case):
    """Movies and pictures have a command each, and share the web hook (#2241)."""

    def setUp(self):
        super().setUp()
        self._patch('motioneye.meyectl.find_command', side_effect=lambda c: f'm {c}')

    def _ui(self, **settings):
        return {**config.motion_camera_dict_to_ui(self.camera), **settings}

    def _save(self, ui):
        self.camera = config.motion_camera_ui_to_dict(ui, self.camera)

    def _commands(self):
        return self.camera['on_movie_end'], self.camera['on_picture_save']

    def test_each_has_its_own_command(self):
        for movie, picture in (
            ('movie.sh %f', 'picture.sh %f; echo 2'),
            ('movie.sh %f', None),
            (None, 'picture.sh %f'),
            ('same.sh', 'same.sh'),
            (None, None),
        ):
            with self.subTest(movie=movie, picture=picture):
                self._save(
                    self._ui(
                        command_storage_enabled=bool(movie),
                        command_storage_exec=movie,
                        command_storage_picture_enabled=bool(picture),
                        command_storage_picture_exec=picture,
                    )
                )

                self.assertEqual(
                    (
                        '; '.join(
                            filter(None, ['m relayevent movie_end %t %f', movie])
                        ),
                        '; '.join(
                            filter(None, ['m relayevent picture_save %t %f', picture])
                        ),
                    ),
                    self._commands(),
                )
                ui = self._ui()
                self.assertEqual(bool(movie), ui['command_storage_enabled'])
                self.assertEqual(movie, ui.get('command_storage_exec'))
                self.assertEqual(bool(picture), ui['command_storage_picture_enabled'])
                self.assertEqual(picture, ui.get('command_storage_picture_exec'))

    def test_the_web_hook_is_not_shown_as_a_command(self):
        relay = 'm relayevent picture_save %t %f'
        self.camera['on_picture_save'] = f'{relay}; {_HOOK}; picture.sh'

        self.assertEqual('picture.sh', self._ui()['command_storage_picture_exec'])

    def _save_from_older_client(self, **settings):
        ui = self._ui(**settings)
        ui.pop('command_storage_picture_enabled')
        ui.pop('command_storage_picture_exec', None)
        self._save(ui)

    def test_an_older_client_sets_both_while_they_are_the_same(self):
        for command in ('one.sh', 'two.sh', None):
            with self.subTest(command):
                self._save_from_older_client(
                    command_storage_enabled=bool(command), command_storage_exec=command
                )

                ui = self._ui()
                self.assertEqual(command, ui.get('command_storage_exec'))
                self.assertEqual(command, ui.get('command_storage_picture_exec'))

    def test_an_older_client_keeps_a_separate_command_for_pictures(self):
        self._save(
            self._ui(
                command_storage_picture_enabled=True,
                command_storage_picture_exec='picture.sh',
            )
        )

        self._save_from_older_client(
            command_storage_enabled=True, command_storage_exec='movie.sh'
        )

        ui = self._ui()
        self.assertEqual('movie.sh', ui['command_storage_exec'])
        self.assertEqual('picture.sh', ui['command_storage_picture_exec'])
