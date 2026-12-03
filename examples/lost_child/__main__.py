"""The demo's commands: `uv run python -m examples.lost_child <command> [options]`.

    find     patrol, find the child, hover over them (find_child.py)
    report   tell the robot where the child is (report_child.py)
    dock     wait for the robot, then land on its pad (dock_robot.py)
    land     land on the pad right away (land_on_pad.py)
    ltest    L-shaped test of the position estimate, no face recognition (l_test.py)

The docstrings and the README here write `lost_child <command>` for short.
"""

import importlib
import sys

COMMANDS = {
    "find": "find_child",
    "report": "report_child",
    "dock": "dock_robot",
    "land": "land_on_pad",
    "ltest": "l_test",
}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        raise SystemExit(__doc__)
    command = sys.argv.pop(1)
    sys.argv[0] = f"lost_child {command}"
    importlib.import_module(f"{__package__}.{COMMANDS[command]}").main()


if __name__ == "__main__":
    main()
