"""Fly a 2 m square in the simulator, then land: `uv run python examples/square.py`.

The same code flies the real drone: replace `connect_sim()` with `Drone.connect()` and press the
drone's button instead of the simulated one (docs/setup.md first).
"""

from hoverctl.sdk import Navigator
from hoverctl.sdk.sim import connect_sim

SIDE_M = 2.0
CORNERS = [(SIDE_M, 0.0), (SIDE_M, SIDE_M), (0.0, SIDE_M), (0.0, 0.0)]


def main() -> None:
    with connect_sim() as drone:
        drone.wait_connected()
        drone.enter_manual()
        drone.link.press_button()  # the real X1: press its power button
        drone.wait_for_takeoff()
        navigator = Navigator(drone)
        for x, y in CORNERS:
            navigator.goto(x, y)
            pose = drone.telemetry().pose
            print(f"at x {pose.x:+.2f}  y {pose.y:+.2f}  alt {pose.alt:.2f} m")
        drone.land()


if __name__ == "__main__":
    main()
