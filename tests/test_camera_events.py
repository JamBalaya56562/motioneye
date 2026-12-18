"""What motion runs when it loses the camera or has it back (#2400)."""

import unittest

from tests.test_notification_settings import _ConfigCase, _find_command

_WEBHOOK = _find_command('webhook')
_LOST_URL = 'https://example.com/lost?camera=%t&at=%H:%M'


def _on(event, url=None):
    # the settings of one event, both actions on
    return {
        f'web_hook_{event}_notifications_enabled': True,
        f'web_hook_{event}_notifications_url': url or f'https://example.com/{event}',
        f'web_hook_{event}_notifications_http_method': 'GET',
        f'web_hook_{event}_notifications_verify': True,
        f'command_{event}_notifications_enabled': True,
        f'command_{event}_notifications_exec': f'echo {event} %t',
    }


class CameraEventsTest(_ConfigCase):
    def setUp(self):
        super().setUp()
        self._write(1, self.camera)

    def test_the_webhook_and_the_command_run_when_the_camera_is_lost(self):
        data = self._save(**_on('lost'))

        self.assertEqual(
            f"{_WEBHOOK} 'GET' 'https://example.com/lost'; echo lost %t",
            data['on_camera_lost'],
        )
        self.assertNotIn('on_camera_found', data)

    def test_and_when_it_is_back(self):
        data = self._save(**_on('found'))

        self.assertEqual(
            f"{_WEBHOOK} 'GET' 'https://example.com/found'; echo found %t",
            data['on_camera_found'],
        )
        self.assertNotIn('on_camera_lost', data)

    def test_the_webhook_url_and_method_come_back_as_they_were_set(self):
        ui = _on('lost', _LOST_URL)
        ui.update({'web_hook_lost_notifications_http_method': 'POSTj'})
        ui.update({'web_hook_lost_notifications_verify': False})
        self._post({**self._get(), **ui})

        got = self._get()

        self.assertEqual(ui, {name: got[name] for name in ui})
        self.assertNotIn('on_camera_lost', dict(got['extra_options']))

    def test_nothing_is_written_while_both_are_off(self):
        self._post({**self._get(), **_on('lost')})
        self.assertIn('\non_camera_lost ', self._read(1))

        self._post(
            {
                **self._get(),
                'web_hook_lost_notifications_enabled': False,
                'command_lost_notifications_enabled': False,
            }
        )

        self.assertNotIn('on_camera_lost', self._read(1))
        got = self._get()
        self.assertFalse(got['web_hook_lost_notifications_enabled'])
        self.assertFalse(got['command_lost_notifications_enabled'])

    def test_a_command_set_as_an_extra_motion_option_shows_as_the_command(self):
        self._write(1, dict(self.camera, on_camera_lost='/usr/local/bin/alert.sh %t'))

        got = self._get()

        self.assertTrue(got['command_lost_notifications_enabled'])
        self.assertEqual(
            '/usr/local/bin/alert.sh %t', got['command_lost_notifications_exec']
        )
        self.assertFalse(got['web_hook_lost_notifications_enabled'])
        self.assertNotIn('on_camera_lost', dict(got['extra_options']))

        self._post(got)

        self.assertIn('\non_camera_lost /usr/local/bin/alert.sh %t\n', self._read(1))

    def test_a_client_without_these_settings_keeps_them(self):
        self._post({**self._get(), **_on('lost'), **_on('found')})
        text = self._read(1)
        ui = {
            name: value
            for name, value in self._get().items()
            if '_lost_' not in name and '_found_' not in name
        }

        self._post(ui)

        self.assertEqual(text, self._read(1))

    def test_a_semicolon_in_the_url_is_refused(self):
        with self.assertRaises(ValueError):
            self._save(**_on('lost', 'https://a/;reboot'))


if __name__ == '__main__':
    unittest.main()
