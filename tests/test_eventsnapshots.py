"""Snapshots at an interval while motion is detected (#3093)."""

import asyncio
from unittest.mock import AsyncMock, Mock, patch

import tornado.testing

from motioneye import eventsnapshots, motionctl


class EventSnapshotsTest(tornado.testing.AsyncTestCase):
    def setUp(self):
        super().setUp()
        self.trigger = AsyncMock(return_value=None)
        self._trigger_patch = patch('motioneye.motionctl.trigger_action', self.trigger)
        self._trigger_patch.start()

    def tearDown(self):
        eventsnapshots.stop_all()
        eventsnapshots._pending.clear()
        self._trigger_patch.stop()
        super().tearDown()

    async def _wait(self, seconds):
        await asyncio.sleep(seconds)

    @tornado.testing.gen_test
    async def test_one_is_taken_at_once_and_then_at_each_interval(self):
        eventsnapshots.start(1, 100)
        await self._wait(0.05)
        self.trigger.assert_called_once_with(1, 'snapshot')

        await self._wait(0.3)
        self.assertGreaterEqual(self.trigger.call_count, 3)
        self.assertTrue(eventsnapshots.running(1))

    @tornado.testing.gen_test
    async def test_none_are_taken_once_stopped(self):
        eventsnapshots.start(1, 100)
        await self._wait(0.05)
        eventsnapshots.stop(1)
        await self._wait(0.3)

        self.assertEqual(1, self.trigger.call_count)
        self.assertFalse(eventsnapshots.running(1))

    @tornado.testing.gen_test
    async def test_cameras_are_stopped_one_by_one(self):
        eventsnapshots.start(1, 100)
        eventsnapshots.start(2, 100)
        eventsnapshots.stop(1)

        self.assertFalse(eventsnapshots.running(1))
        self.assertTrue(eventsnapshots.running(2))

    @tornado.testing.gen_test
    async def test_a_slow_motion_gets_one_request_at_a_time(self):
        answer = asyncio.Event()

        async def slow(*args):
            await answer.wait()

        self.trigger.side_effect = slow

        eventsnapshots.start(1, 50)
        await self._wait(0.3)
        self.assertEqual(1, self.trigger.call_count)

        answer.set()
        await self._wait(0.2)
        self.assertGreater(self.trigger.call_count, 1)

    @tornado.testing.gen_test
    async def test_a_failing_snapshot_stops_them(self):
        self.trigger.return_value = 'failed'

        eventsnapshots.start(1, 50)
        await self._wait(0.3)

        self.assertEqual(1, self.trigger.call_count)
        self.assertFalse(eventsnapshots.running(1))

    @tornado.testing.gen_test
    async def test_starting_again_keeps_one_timer(self):
        eventsnapshots.start(1, 100)
        eventsnapshots.start(1, 100)
        await self._wait(0.35)

        # two timers would take about twice as many
        self.assertLessEqual(self.trigger.call_count, 5)


class MotionStopsThemTest(tornado.testing.AsyncTestCase):
    def tearDown(self):
        eventsnapshots.stop_all()
        super().tearDown()

    def test_stopping_motion_stops_them(self):
        with patch('motioneye.motionctl.trigger_action', AsyncMock()):
            eventsnapshots.start(1, 1000)

        with patch('motioneye.motionctl.running', return_value=False):
            motionctl.stop()

        self.assertFalse(eventsnapshots.running(1))

    @tornado.testing.gen_test
    async def test_pausing_motion_detection_stops_them(self):
        with patch('motioneye.motionctl.trigger_action', AsyncMock()):
            eventsnapshots.start(1, 1000)

        fetch = AsyncMock(return_value=Mock(error=None, body=b'Done'))
        with (
            patch('motioneye.motionctl.camera_id_to_motion_camera_id', return_value=1),
            patch('motioneye.motionctl.AsyncHTTPClient') as client,
        ):
            client.return_value.fetch = fetch
            await motionctl.set_motion_detection(1, 'pause')

        self.assertFalse(eventsnapshots.running(1))
