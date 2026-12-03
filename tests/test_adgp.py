"""ADGP framing: what goes into a Bluetooth write comes back out of the reassembler."""

import pytest

from hoverctl import adgp


def test_short_message_is_one_frame_and_round_trips():
    frames = adgp.encode(b"\x08\x01", seq=7)
    assert len(frames) == 1
    assert frames[0][0] == adgp.MAGIC

    message = adgp.Reassembler().feed(frames[0])

    assert message == adgp.Message(seq=7, type=adgp.TYPE_RPC, payload=b"\x08\x01")


def test_long_message_is_split_and_reassembled_in_any_order():
    payload = bytes(range(256)) * 5
    frames = adgp.encode(payload, seq=3, msg_type=adgp.TYPE_PUSH)
    assert len(frames) > 1
    assert all(len(frame) <= adgp.MAX_FRAME for frame in frames)

    reassembler = adgp.Reassembler()
    results = [reassembler.feed(frame) for frame in reversed(frames)]

    assert results[:-1] == [None] * (len(frames) - 1)
    assert results[-1] == adgp.Message(seq=3, type=adgp.TYPE_PUSH, payload=payload)


def test_corrupted_frame_is_refused():
    frame = bytearray(adgp.encode(b"hello", seq=1)[0])
    frame[-2] ^= 0xFF  # a payload byte: the payload checksum no longer matches

    with pytest.raises(ValueError, match="checksum"):
        adgp.Reassembler().feed(bytes(frame))


def test_crc8_known_value():
    # CRC-8 (poly 0x07, init 0) of "123456789" is the standard check value 0xF4
    assert adgp.crc8(b"123456789") == 0xF4
