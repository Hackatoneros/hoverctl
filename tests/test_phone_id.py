"""`hoverctl phone-id` reads the settings out of the Hover app's own log."""

from hoverctl import config
from hoverctl.applog.phone_id import find_settings

LOG = """\
1794664531.191 30899 31182 D [mxlogger_info]: get_ble_encry_list_request {
1794664531.191 30899 31182 D [mxlogger_info]:   phone_id: "1234567890123456789"
1794664531.191 30899 31182 D [mxlogger_info]:   request_type: REQUEST_CONNECT
1794664531.191 30899 31182 D [mxlogger_info]: }
1794664531.300 30899 31182 D [SomethingElse]:   phone_id: "not the app"
1794664544.578 30899 31182 D [mxlogger_info]: wifi_start_request {
1794664544.578 30899 31182 D [mxlogger_info]:   country: "CH"
1794664544.578 30899 31182 D [mxlogger_info]:   frequency_strategy: USE_BEST_AVAILABLE_UNSET
1794664544.578 30899 31182 D [mxlogger_info]:   password: "hunter2hunter2"
1794664544.578 30899 31182 D [mxlogger_info]:   rate_strategy: RATE_DOWNLOAD
1794664544.578 30899 31182 D [mxlogger_info]:   ssid: "HoverX1_000000"
1794664560.000 30899 31182 D [mxlogger_info]: get_ble_encry_list_request {
1794664560.000 30899 31182 D [mxlogger_info]:   phone_id: "1234567890123456789"
"""


def test_finds_phone_id_and_wifi_name_once_each():
    assert list(find_settings(LOG.splitlines())) == [
        (config.PHONE_ID, "1234567890123456789"),
        (config.WIFI_SSID, "HoverX1_000000"),
    ]


def test_never_reports_the_password():
    assert all("hunter2" not in value for _, value in find_settings(LOG.splitlines()))


def test_other_logs_give_nothing():
    assert list(find_settings(["1.0 1 2 D [mxlogger_info]: heartbeat_info_request {"])) == []
