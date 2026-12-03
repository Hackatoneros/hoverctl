# Protocol notes

How the HoverAir X1 talks to its phone app, as far as hoverctl needs it. Worked out in
November 2026 from the Android app (v3.12.0) and from captures of our own drone and phone, for
interoperability: to fly a drone we own from a laptop. Nothing here comes from the vendor, none
of it is guaranteed, and a firmware or app update can change any of it. Only the original X1
("HOVER CAMERA X1") was tested: no other Hover model.

hoverctl ships no vendor code and no vendor schema. The few messages it needs are encoded by hand
in [`pbwire.py`](../src/hoverctl/pbwire.py) and [`protocol.py`](../src/hoverctl/protocol.py).

## Channels

The drone's Wi-Fi is `HoverX1_<last 6 digits of the serial number>`, the drone is `192.168.43.1`.

| What | Channel | Status |
|---|---|---|
| Commands, queries, telemetry (mode, state, battery, land, Wi-Fi start) | Bluetooth LE service `0xFE45`: write `6e400002-b5a3-f393-e0a9-e50e24dcca9e`, notify `6e400003-…`. `RpcRequest` / `RpcResponse` / `PushMessage` protobuf in ADGP framing ([`adgp.py`](../src/hoverctl/adgp.py)) | Works |
| Telemetry push | BLE `PushMessage`, `flight_engineering_info_event=16`: position and velocity xyz, motor rpm, battery V/A | Works, fixed **1 Hz** |
| Manual sticks | UDP to `192.168.43.1:19091` from local port 19091, every 33 ms, a raw protobuf `RockerControlCommand` (no header, no handshake) | Works |
| Wi-Fi RPC | HTTP POST `http://192.168.43.1:1234/rpc`, body = raw `RpcRequest`, reply = raw `RpcResponse`. The app sends `heartbeat_info_request=70` here at 1 Hz | Works |
| Live video | UDP, the drone pushes **RTP/H.264, 1280×720, 30 fps** (payload type 96) to the client's **port 7078** after the Manual Control session starts | Works |

**Connecting over Bluetooth.** No pairing and no encryption. Right after connecting, the app sends
`get_ble_encry_list_request` with its phone id, and the drone replies with the phone ids bound to
it. hoverctl sends the id of a phone already bound to your drone (`HOVERCTL_PHONE_ID`, see
[setup.md](setup.md)). Then, like the app on every connect, it sends `set_time_utc_request=37`
(UTC seconds, whole-hour zone) and `connect_type_request=75` (`CONNECT_TYPE_APP`). The drone takes
**one Bluetooth client at a time**: close the Hover app before using hoverctl.

**Wi-Fi.** The drone's access point only runs after a `wifi_start_request` over Bluetooth, and
that request carries the password. So the password is whatever the last client asked for:
hoverctl sends yours (`HOVERCTL_WIFI_PASSWORD`) on every Bluetooth connect. A drone restart turns
the access point off until the next connect.

## Messages

- `RockerControlCommand { int64 seq_num=1; int64 timestamp=2 (ms); RawManualControlCommand command=3 }`
- `RawManualControlCommand { control_source_type=1; is_sport_mode=2; roll=3; pitch=4; thrust=5; yaw=6; gimbal=7 }`.
  The axes are floats (fixed32) from -100 to 100. `control_source_type` is a `ConnectType`: the
  app's button pad sends `APP_CROSS_KEY=6` (starting at 28, then +3 per tick), its analog joystick
  sends `APP=1`. The schema is **proto2** and the app sets roll, pitch, thrust and yaw on every
  tick, so **zero axes are on the wire** (`1d 00000000`...). `seq_num` starts at 2, `timestamp` is
  the wall clock in milliseconds.
- `RpcRequest { int32 id=6; oneof request {...} }`:
  - `abort_flight_request=40`: this is **land**, and the app uses it.
  - `set_flight_mode_request=54` (a `FlightModeConfig`): HOVER=1, REVEAL=2, FOLLOW=3, ORBIT=4,
    MANUAL=255.
  - `takeoff_request=1023`: exists, but the X1 reports that it does not support it (below).
  - `wifi_start_request=25` (`WifiParams`: ssid, password, type=AP, country).
  - `enter_preview_mode_request=254` (`EnterPreview`: `udp_server_ip`, `flight_mode_manual`,
    `camera_start_preview{enable, codec}`, `connect_type`): the app's home-page preview. Stop it
    with `camera_start_preview_request=240` (enable=false), then `exit_preview_mode_request=250`.
  - `set_flight_mode_to_manual_request=46`: on its own, the drone acks it and then **falls back
    to the mode set on the drone**. It only holds inside the session below.
- No live roll, pitch or yaw: the schema has an analytics event with attitude, but the X1 never
  sent it in our captures. Heading is therefore an estimate ([sdk.md](sdk.md)).

## The Manual Control session

Manual Control is a **session**, not one mode request. After the Wi-Fi start, everything goes
over the **Wi-Fi RPC**, not Bluetooth, in this order:

0. `connect_type_request=75` (`CONNECT_TYPE_APP`), as soon as the client joins the Wi-Fi.
1. `heartbeat_info_request=70` every 1 s. The first reply means "drone connected", and the 30 Hz
   stick stream starts, neutral included.
2. `switch_to_manual_capture_request=249` (true).
3. `set_udp_server_ipaddress_request=245` (the client's IP, so video goes there on port 7078).
4. `set_flight_mode_to_manual_request=46` (true).
5. `camera_start_preview_request=240` (enable, session 0, AVC).
6. About 0.5 s later the drone pushes `FLIGHT_MODE_CHANGE_EVENT MANUAL`.

To leave: `camera_start_preview(false)`, `set_flight_mode_to_manual(false)`,
`exit_preview_mode_request`. `DroneLink.enter_manual()` runs the session; the cockpit's
**MANUAL CONTROL** button calls it.

### Three details the drone insists on

Our first packets were sent without error and the drone never moved. hoverctl now matches the app
on all three points, and the drone follows the sticks:

1. **`connect_type_request(APP)`** after every Bluetooth connect and every Wi-Fi connect. It is
   the only request that names the controlling client.
2. **`control_source_type` 6** (the button pad), not 1. `--control-source app` sends 1, as the
   app's analog joystick does.
3. **Zero axes on the wire.** proto3-style encoding leaves zeros out; the app writes every axis on
   every tick.

## Stick signs

hoverctl's own signs (`Axes`) are + = forward, right, up, turn right, camera up. The packet uses
other signs, and `protocol.py` converts in one place (`PITCH_FORWARD`, `ROLL_RIGHT`, `THRUST_UP`,
`YAW_RIGHT`, `GIMBAL_UP`). `--dry-run` prints the packet values. Packet value → motion, relative
to the camera:

| Packet field | −100 | +100 | Evidence |
|---|---|---|---|
| pitch (4) | forward | back | the app's Forward button sends pitch −; test flights |
| roll (3) | left | right | test flights: roll + moved 90° clockwise of pitch − (z-down frame) |
| thrust (5) | up | down | the app's Up sends −; in flight, thrust − took z from −0.58 to −1.42 m |
| yaw (6) | turn left | turn right | test flights |
| gimbal (7) | camera up | camera down | the app's gimbal-up button sends −100 |

The app's pad is drawn for someone facing the camera, so its "Right" and "Turn right" send roll −
and yaw −. The drone has a Head / Back heading setting; everything above is with Head (the
default). Back is untested.

## What the X1 does not let a client do

- **Take off.** Every takeoff uses the **drone's button**. The X1 reports
  `support_takeoff_request` and `support_one_click_takeoff_request` as false, and the app's X1
  screen has no takeoff button. The state sequence is PRE_TAKEOFF, TAKING_OFF, then FLYING_MANUAL
  (or FLYING_TRAJ in Follow). During TAKING_OFF the drone flies its own climb and may drift; no
  request controls it. Correct the drift once the state reads `flying_manual`.
- **Go faster than stick 100.** The X1 lists no tunable speed for MANUAL. The only speed-related
  field left is `is_sport_mode` in the stick packet, which the app never sets. hoverctl offers it
  as a **SPORT** toggle, off by default (off = the app's packet, byte for byte). Whether the
  firmware reads the flag is **untested**: it may do nothing.
- **A better preview.** 1280×720 AVC at 30 fps is what the app gets too. A preview-resolution
  request exists in the schema but the app never sends it; hoverctl offers it as **HD (try)**, SD
  by default. Untested: the drone may refuse it, ignore it, or already be sending its best.
- **Read the camera tilt.** The X1 sends no live gimbal angle, and in MANUAL the tilt is a rate
  command (the gimbal stick axis). hoverctl estimates the angle from the stick it sent
  ([sdk.md](sdk.md), "Camera tilt").

## Other behaviour seen in flight

- **Follow needs a person in view.** It refuses takeoff with `TAKEOFF_NOT_TRACKING` unless the
  camera sees someone. Follow tracking runs on the drone: the app sends no steering.
- The position in the telemetry is in a frame that resets at every takeoff, z down. After landing
  the values jump to another frame.

## If you capture your own traffic

- **VPN-based capture apps break the video**: the app binds its sockets to the drone's Wi-Fi, a
  VPN blocks that, and the preview goes black. Use Android's Bluetooth HCI snoop log and
  `adb logcat` instead ([`hoverctl/applog`](../src/hoverctl/applog/)).
- **Treat raw logcat as a secret.** The app's log can contain your account details in plain text.
  `hoverctl phone-id` prints only the two values it needs. Do not share raw logs.
- Joining the drone's Wi-Fi drops the laptop's internet. macOS may also switch back to a known
  network: turn off Auto-Join on your usual network while flying.
