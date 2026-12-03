# Web cockpit and terminal teleop

The cockpit is one HTML page ([`web.html`](../src/hoverctl/web.html), no build step, no
dependencies) served by `hoverctl fly` and `hoverctl sim`. It is **optional**: it is a client of
the [HTTP API](api.md) like any other, and `--headless` leaves it out.

```bash
uv run hoverctl sim                  # the cockpit against the simulator, http://127.0.0.1:8090
uv run hoverctl fly                  # the real drone, http://127.0.0.1:8077
uv run hoverctl fly --headless       # no cockpit: SDK and HTTP API only
uv run hoverctl sticks               # keyboard teleop in the terminal, no browser
uv run hoverctl sticks --dry-run     # print the packets, send nothing
uv run hoverctl video                # receive the video only: stats + a raw dump in recordings/
uv run hoverctl status               # the drone's state over Bluetooth
```

![The cockpit in flight](assets/step-4-fly.png)

## Keys

![Keys](assets/keys.svg)

| Keys | Action |
|---|---|
| `W` `S` / `A` `D` | forward, back / left, right |
| `I` `K` / `J` `L` | up, down / turn left, right |
| `U` `O` | camera up, down |
| `Space` | **STOP**: sticks neutral, autopilot cancelled, the drone hovers |
| `-` `=` | speed cap down, up |
| `\` or `Tab` | SPORT on / off (see [protocol.md](protocol.md): it may do nothing) |
| `M` | map view |
| `V` | shrink the video to a picture-in-picture |
| `P` `R` | photo, record (on the laptop) |

Keys work together (diagonals), the on-screen sticks follow them, and every key is released when
the tab loses focus. Mouse and touch dragging work too. Readouts name the direction (`fwd 28`,
`up 40`), never a packet sign. In the terminal teleop, `Q` quits; it only sees key auto-repeat,
so one key at a time and a tap moves for about 0.5 s. Use the cockpit for diagonals.

## What the page shows

- **Top bar:** the drone's mode and flight state as chips, then battery, Bluetooth (age of the
  last message, red after 1 s), Wi-Fi and video fps (red when frames stop for 2 s).
- **Video**, with a banner during PRE-TAKEOFF and TAKING OFF: the drone flies its own climb then.
- **Right panel:** heading (an estimate, marked as such), altitude, camera tilt (estimated),
  speed, the autopilot's state, then MANUAL CONTROL, LAND (click twice within 3 s), speed presets,
  camera tilt presets and VIDEO START / STOP.
- **Map view (`M`):** the drone's estimated path in its takeoff frame, patrol waypoints, and
  optional layers: a robot's occupancy map, a Gaussian splat of the room ([sdk.md](sdk.md),
  "Map view").
- **DETAILS** (closed by default): odometry, storage, stick packets with their hex, video stats.

![Map view during a patrol](assets/step-5-map.png)

## Safety built into the stick path

- **Speed cap:** `--max` (default 60 of 100) caps every axis. Inputs ramp like the app's: start at
  28, then +3 per tick; release is instant.
- **Dead man:** sticks go neutral 0.3 s after the last input (tab closed, key released, page
  frozen). Exit, Ctrl-C, SIGTERM or an error send 0.5 s of neutral.
- **Interlock:** hoverctl sends **no stick packet at all** outside a Manual Control session.
  Inside it, it sends neutral packets all the time, like the app's joystick screen, and
  non-neutral values only while the drone itself reports MANUAL (a reading under 5 s old, link
  up). STOP, or a mode change away from MANUAL, zeroes the sticks within one tick and the page
  shows them as LOCKED. `--no-ble` turns the interlock off, with a warning.
- **One pilot:** open the page in one tab. `--bind 0.0.0.0` lets anyone on the network fly it:
  the API has no authentication.

The autopilot adds its own rules on top (geofence, altitude, low battery, link and video loss):
see [sdk.md](sdk.md), "Safety rules".

## Diagnostics

- **STICKS panel (DETAILS):** `gate` is `no session` (nothing sent), `session-neutral` (neutral
  only: no fresh MANUAL reading) or `live`. `last packet sent` shows hoverctl's signs, the packet
  values and the hex. `--stick-log PATH` appends every packet sent as a JSON line.
- **Video:** the first datagrams are shown in hex while nothing decodes. Force the codec with
  `--codec h264|hevc`; strip a fixed header with `--skip N`.
- **Without the drone:** `uv run python -m hoverctl.devsend [--mode rtp | --codec hevc]` sends an
  ffmpeg test pattern to `127.0.0.1:7078`; `--replay recordings/<dump>.udp` replays a real capture
  with its original timing.
