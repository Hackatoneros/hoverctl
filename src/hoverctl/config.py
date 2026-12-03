"""Settings that belong to one drone and its owner, never to the code.

They come from the environment, or from a `.env` file in the folder hoverctl is started from
(`KEY=value` lines; the environment wins). See `.env.example` and docs/setup.md.

    HOVERCTL_PHONE_ID        the id your Hover app sends in its Bluetooth handshake
    HOVERCTL_WIFI_SSID       the drone's Wi-Fi name, HoverX1_<last 6 digits of its serial number>
    HOVERCTL_WIFI_PASSWORD   the password hoverctl gives the drone's Wi-Fi (8+ characters)
    HOVERCTL_WIFI_COUNTRY    two-letter country code of the access point (default CH)
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

ENV_FILE = Path(".env")
PHONE_ID = "HOVERCTL_PHONE_ID"
WIFI_SSID = "HOVERCTL_WIFI_SSID"
WIFI_PASSWORD = "HOVERCTL_WIFI_PASSWORD"
WIFI_COUNTRY = "HOVERCTL_WIFI_COUNTRY"
DEFAULT_WIFI_COUNTRY = "CH"  # what every test flight used
MIN_WIFI_PASSWORD = 8  # WPA2: the drone refuses shorter ones
SETUP_DOC = "docs/setup.md"


class MissingSetting(ValueError):
    """A setting the real drone needs is not there. The message says which and where to put it."""


@dataclass(frozen=True)
class DroneSettings:
    phone_id: str | None = None
    wifi_ssid: str | None = None
    wifi_password: str | None = None
    wifi_country: str = DEFAULT_WIFI_COUNTRY


def read_env_file(path: Path = ENV_FILE) -> dict[str, str]:
    """`KEY=value` lines of a .env file; blank lines, comments and quotes around values dropped."""
    if not path.is_file():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.strip().removeprefix("export ").partition("=")
        if separator and key and not key.startswith("#"):
            values[key.strip()] = value.strip().strip("\"'")
    return values


def load(environ: Mapping[str, str] | None = None) -> DroneSettings:
    """The settings from `environ` (default: the .env file, then the process environment)."""
    if environ is None:
        environ = {**read_env_file(), **os.environ}
    return DroneSettings(
        phone_id=environ.get(PHONE_ID) or None,
        wifi_ssid=environ.get(WIFI_SSID) or None,
        wifi_password=environ.get(WIFI_PASSWORD) or None,
        wifi_country=environ.get(WIFI_COUNTRY) or DEFAULT_WIFI_COUNTRY,
    )


def require(value: str | None, name: str, what: str) -> str:
    if value:
        return value
    raise MissingSetting(f"{name} is not set ({what}). Put it in .env: see {SETUP_DOC}")
