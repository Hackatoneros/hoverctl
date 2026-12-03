"""The stick datagram and the few RPC messages, on the protobuf wire format."""

import struct

from hoverctl import pbwire
from hoverctl.protocol import (
    CONTROL_SOURCE_CROSS_KEY,
    NEUTRAL,
    Axes,
    encode_rocker_command,
    to_packet,
)

ROLL, PITCH, THRUST, YAW, GIMBAL = 3, 4, 5, 6, 7
SPORT = 2


def _command(packet: bytes) -> pbwire.Fields:
    return pbwire.parse(pbwire.parse(packet)[3][0])


def _axis(command: pbwire.Fields, field: int) -> float:
    return struct.unpack("<f", command[field][0])[0]


def test_neutral_packet_carries_every_axis_as_zero():
    # the app writes all five axes on every tick: a packet without them is not the app's
    packet = encode_rocker_command(seq_num=2, timestamp_ms=1_700_000_000_000, axes=NEUTRAL)
    outer = pbwire.parse(packet)
    command = _command(packet)

    assert outer[1] == [2]
    assert outer[2] == [1_700_000_000_000]
    assert command[1] == [CONTROL_SOURCE_CROSS_KEY]
    assert [_axis(command, field) for field in (ROLL, PITCH, THRUST, YAW, GIMBAL)] == [0.0] * 5
    assert SPORT not in command


def test_forward_and_up_are_negative_on_the_wire():
    # our signs: + = forward, right, up, turn right, camera up; the drone's frame has z down
    axes = Axes(roll=10, pitch=20, thrust=30, yaw=40, gimbal=50)
    command = _command(encode_rocker_command(1, 0, axes))

    assert _axis(command, ROLL) == 10
    assert _axis(command, PITCH) == -20
    assert _axis(command, THRUST) == -30
    assert _axis(command, YAW) == 40
    assert _axis(command, GIMBAL) == -50


def test_to_packet_is_its_own_inverse():
    axes = Axes(roll=1, pitch=-2, thrust=3, yaw=-4, gimbal=5)
    assert to_packet(to_packet(axes)) == axes


def test_sport_flag_only_when_asked():
    assert _command(encode_rocker_command(1, 0, NEUTRAL, sport=True))[SPORT] == [1]


def test_scaled_clamps_to_the_limit():
    assert Axes(pitch=1.0, yaw=-1.0).scaled(150, 100) == Axes(pitch=100, yaw=-100)


def test_handshake_request_names_the_phone():
    request = pbwire.parse(pbwire.encode_handshake_request(request_id=9, phone_id="12345"))
    body = pbwire.parse(request[pbwire.REQ_GET_BLE_ENCRY_LIST][0])

    assert request[pbwire.REQUEST_ID] == [9]
    assert body[1] == [b"12345"]
    assert body[2] == [pbwire.HANDSHAKE_REQUEST_CONNECT]


def test_wifi_start_request_carries_name_password_and_country():
    request = pbwire.parse(pbwire.encode_wifi_start_request(4, "HoverX1_000000", "secret-pw", "CH"))
    body = pbwire.parse(request[pbwire.REQ_WIFI_START][0])

    assert b"HoverX1_000000" in body[2]
    assert b"secret-pw" in body[3]
    assert b"CH" in body[5]
