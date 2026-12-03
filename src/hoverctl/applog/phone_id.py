"""Find the phone id your Hover app sends in its Bluetooth handshake, and the drone's Wi-Fi name.

The drone answers a phone id it already knows (docs/protocol.md, "Connecting over Bluetooth").
The Android app logs every RPC to logcat as protobuf text, so both values are in its log:

    get_ble_encry_list_request {
      phone_id: "..."
    wifi_start_request {
      ssid: "HoverX1_..."

With the phone on USB (USB debugging on, `adb devices` lists it) run `hoverctl phone-id`, then
open the Hover app and connect to the drone; tap Manual Control to see the Wi-Fi name too.
`hoverctl phone-id <file>` reads a saved `adb logcat` instead.
"""

import re
import subprocess
from collections.abc import Iterable, Iterator
from pathlib import Path

from .. import config
from .capture import APP_LOG_TAG, adb_binary

HANDSHAKE_REQUEST = "get_ble_encry_list_request {"
WIFI_REQUEST = "wifi_start_request {"
PHONE_ID_FIELD = re.compile(r'\bphone_id: "([^"]+)"')
SSID_FIELD = re.compile(r'\bssid: "([^"]+)"')
FIELD_WINDOW = 8  # the field follows its request within this many log lines


def find_settings(lines: Iterable[str]) -> Iterator[tuple[str, str]]:
    """(setting name, value) for each new phone id and Wi-Fi name the app's log shows."""
    wanted = {
        HANDSHAKE_REQUEST: (config.PHONE_ID, PHONE_ID_FIELD),
        WIFI_REQUEST: (config.WIFI_SSID, SSID_FIELD),
    }
    seen: set[tuple[str, str]] = set()
    name, field, lines_left = "", None, 0
    for line in lines:
        if APP_LOG_TAG not in line:
            continue
        for request, (request_name, request_field) in wanted.items():
            if request in line:
                name, field, lines_left = request_name, request_field, FIELD_WINDOW
        if field is None or lines_left <= 0:
            continue
        lines_left -= 1
        match = field.search(line)
        if match and (name, match.group(1)) not in seen:
            seen.add((name, match.group(1)))
            yield name, match.group(1)
            field = None


def _adb_lines() -> Iterator[str]:
    adb = adb_binary()
    print("Waiting for the phone (USB debugging on)...", flush=True)
    subprocess.run([adb, "wait-for-device"], check=True)
    print("Phone connected. Open the Hover app and connect to the drone. Ctrl+C to stop.")
    with subprocess.Popen(
        [adb, "logcat", "-v", "epoch", "-T", "1"],
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as process:
        yield from process.stdout


def run(log: Path | None) -> None:
    """Print each setting found as a line for .env."""
    if log is None:
        lines: Iterable[str] = _adb_lines()
    else:
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    found = False
    for name, value in find_settings(lines):
        found = True
        print(f"{name}={value}", flush=True)
    if not found:
        print(f"No handshake in the log: is it the Hover app's logcat (tag {APP_LOG_TAG})?")
