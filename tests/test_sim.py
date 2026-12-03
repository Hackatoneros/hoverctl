"""The simulator end to end: the same Drone the real link drives, nothing leaves the laptop."""

import shutil

import pytest

from hoverctl.sdk import Navigator
from hoverctl.sdk.sim import connect_sim

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="the camera needs ffmpeg")


@pytest.fixture
def flying_drone():
    drone = connect_sim(seed=1)
    try:
        assert drone.wait_connected(timeout=5)
        assert drone.enter_manual()["ok"]
        drone.link.press_button()  # the real X1 only takes off from its own button
        drone.wait_for_takeoff(timeout=20)
        yield drone
    finally:
        drone.close()


def test_takes_off_moves_and_lands(flying_drone):
    drone = flying_drone
    start = drone.telemetry().pose

    drone.move(fwd=0.5, seconds=2.0)
    moved = drone.telemetry().pose

    distance = ((moved.x - start.x) ** 2 + (moved.y - start.y) ** 2) ** 0.5
    assert distance > 0.3
    assert drone.land()["ok"]


def test_navigator_refuses_a_target_outside_the_geofence(flying_drone):
    navigator = Navigator(flying_drone)

    with pytest.raises(ValueError):
        navigator.goto(1000.0, 0.0)
