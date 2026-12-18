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

"""Snapshots at an interval while motion is detected (#3093).

motion's own snapshot_interval runs all the time, not only during an event,
so motionEye asks it for a snapshot at each interval through its action API,
which works with webcontrol_parms 0, unlike changing snapshot_interval.
"""

from __future__ import annotations

import logging

from tornado.ioloop import IOLoop, PeriodicCallback

from motioneye import motionctl

_timers: dict[int, PeriodicCallback] = {}
_pending: set[int] = set()


def start(camera_id: int, interval: int) -> None:
    """Take a snapshot now and then every interval milliseconds."""

    stop(camera_id)
    logging.debug(
        f'taking snapshots every {interval} ms during the event of camera {camera_id}'
    )
    timer = PeriodicCallback(lambda: _take(camera_id), interval)
    _timers[camera_id] = timer
    timer.start()
    _take(camera_id)


def stop(camera_id: int) -> None:
    timer = _timers.pop(camera_id, None)
    if timer is not None:
        timer.stop()
        logging.debug(f'no more event snapshots for camera {camera_id}')


def stop_all() -> None:
    for camera_id in list(_timers):
        stop(camera_id)


def running(camera_id: int) -> bool:
    return camera_id in _timers


def _take(camera_id: int) -> None:
    # a slow motion would otherwise get more and more requests at once
    if camera_id in _pending:
        return

    _pending.add(camera_id)
    IOLoop.current().spawn_callback(_snapshot, camera_id)


async def _snapshot(camera_id: int) -> None:
    try:
        error = await motionctl.trigger_action(camera_id, 'snapshot')

    finally:
        _pending.discard(camera_id)

    if error is not None:
        # trigger_action logged it; stop, not log it again at each interval
        stop(camera_id)
