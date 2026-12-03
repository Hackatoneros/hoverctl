"""Per-drone settings come from .env or the environment, and never from the code."""

import pytest

from hoverctl import config


def test_env_file_is_read_and_the_environment_wins(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(
        "# my drone\n"
        'HOVERCTL_PHONE_ID="111"\n'
        "export HOVERCTL_WIFI_SSID=HoverX1_000000\n"
        "\n"
        "HOVERCTL_WIFI_PASSWORD=from-file\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(config.WIFI_PASSWORD, "from-environment")
    monkeypatch.delenv(config.PHONE_ID, raising=False)
    monkeypatch.delenv(config.WIFI_SSID, raising=False)
    monkeypatch.delenv(config.WIFI_COUNTRY, raising=False)

    settings = config.load()

    assert settings.phone_id == "111"
    assert settings.wifi_ssid == "HoverX1_000000"
    assert settings.wifi_password == "from-environment"
    assert settings.wifi_country == config.DEFAULT_WIFI_COUNTRY


def test_nothing_is_built_in():
    assert config.load({}) == config.DroneSettings()
    assert config.DroneSettings().phone_id is None


def test_missing_setting_says_which_and_where():
    with pytest.raises(config.MissingSetting, match=r"HOVERCTL_PHONE_ID.*\.env"):
        config.require(None, config.PHONE_ID, "the id your Hover app sends")


def test_link_refuses_to_start_without_a_phone_id(tmp_path, monkeypatch):
    pytest.importorskip("bleak")
    from hoverctl.ble import DroneLink

    monkeypatch.chdir(tmp_path)
    for name in (config.PHONE_ID, config.WIFI_SSID, config.WIFI_PASSWORD):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(config.MissingSetting, match=config.PHONE_ID):
        DroneLink()
    DroneLink(phone_id="1", ssid="HoverX1_000000", wifi_password="12345678")  # not started
