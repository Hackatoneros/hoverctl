<p align="center">
  <sub>🏆 &nbsp;<b>TRACK WINNER</b> &nbsp;·&nbsp; LEUKERBAD ROBOTICS HACKATHON 2026 &nbsp;·&nbsp; RESILIENT &amp; SAFE CITY</sub>
</p>

<p align="center">
  <img src="docs/assets/hero.svg" alt="hoverctl: fly the HoverAir X1 from your laptop" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-e9ecf1?style=flat-square&labelColor=0c0e13"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11+-e9ecf1?style=flat-square&labelColor=0c0e13">
  <img alt="Drone: HoverAir X1 only" src="https://img.shields.io/badge/drone-HoverAir_X1_only-e9ecf1?style=flat-square&labelColor=0c0e13">
  <img alt="Unofficial" src="https://img.shields.io/badge/unofficial-not_affiliated-b4443e?style=flat-square&labelColor=0c0e13">
</p>

**hoverctl** flies a [HoverAir X1](https://hoverair.com) from a laptop instead of the phone app:
a Python SDK, an autopilot with safety rules, a simulator, an HTTP API, and an optional web
cockpit with live video.

It started as a hackathon project. At the Leukerbad Robotics Hackathon 2026 our team needed a drone
that software could fly, to find a lost child and guide a ground robot to them. The X1 has no SDK,
so we worked out how its app talks to it and wrote our own. This repository is that work,
cleaned up.

> [!IMPORTANT]
> **Unofficial.** hoverctl is not affiliated with, endorsed by or supported by Zero Zero
> Robotics. *HoverAir* and *X1* are trademarks of their owner. The protocol was worked out from
> the Android app and our own drone, for interoperability; it contains no vendor code, and an
> app or firmware update can break it at any time.
>
> **HoverAir X1 only.** It was built and flown on the original X1. We make no claim about any
> other Hover model.
>
> **You fly at your own risk.** Sticks sent by software can crash a drone or hurt someone. Read
> [Safety](#safety) first, and follow your local drone rules.

<p align="center">
  <img src="docs/assets/patrol.gif" alt="The cockpit's map view while the simulator flies a patrol" width="100%">
  <br>
  <sub>The autopilot flying a patrol in the simulator, seen in the cockpit's map view. No drone needed to try it.</sub>
</p>

## Try it in a minute, without a drone

You need [uv](https://docs.astral.sh/uv/) and `ffmpeg`.

```bash
git clone https://github.com/Hackatoneros/hoverctl && cd hoverctl
uv sync
uv run hoverctl sim          # opens the cockpit on http://127.0.0.1:8090
```

In the page: **MANUAL CONTROL**, then press the simulated takeoff button from another terminal:

```bash
curl -XPOST localhost:8090/sim/button
```

Fly with `W A S D` and `I J K L`, **Space** stops. Or let the autopilot do it:

```bash
curl -XPOST localhost:8090/goto -d '{"x": 2, "y": 0}'
uv run python examples/square.py       # the same from Python: a 2 m square, then land
```

The simulator speaks the same API as the real drone, so everything you write against it runs
unchanged on the X1.

## What is in the box

| | |
|---|---|
| **Python SDK** | `Drone` (sticks, telemetry and video streams, photos, MP4 recording), `Navigator` (go to a point, turn, climb), `Patrol` (waypoints with dwell and scans) |
| **Autopilot with safety rules** | STOP always wins, geofence, altitude limit, return home on low battery, land on link or video loss |
| **Position estimate** | The X1 reports no heading, so hoverctl estimates one from the sticks it sent and from optical flow in the video. The estimator is pluggable |
| **Simulator** | The same interface with a simulated X1: develop and test with nothing in the air |
| **HTTP API** | Everything above over JSON, plus a stdlib-only Python 3.8 client and an example ROS1 node |
| **Web cockpit** *(optional)* | One HTML page: live video, sticks, compass, map, STOP. `--headless` leaves it out |
| **Camera patrols** *(optional)* | Explore a room and avoid walls using monocular depth: bounce, reflect, lawnmower sweep |
| **Protocol notes** | What we learned about how the X1 talks: [docs/protocol.md](docs/protocol.md) |

## The drone

<p align="center">
  <img src="docs/assets/drone.svg" alt="The HoverAir X1: prop cages, power button, mode button, camera" width="100%">
</p>

The HoverAir X1 is a 125 g folding camera drone with caged propellers. It is made to fly itself
and to be controlled from a phone. Two facts shape everything hoverctl does:

- **Only the drone's own button starts a takeoff.** Software cannot. Every flight starts with a
  person pressing it.
- **It reports position and speed once a second, and no heading.** Everything that needs a
  heading works on an estimate, and the cockpit marks it as one.

## Fly the real drone

Short version; the full guide with troubleshooting is [docs/setup.md](docs/setup.md).

```bash
cp .env.example .env         # then fill in the four values below
uv run hoverctl phone-id     # once: reads the id your Hover app uses (Android phone on USB)
uv run hoverctl fly          # then open http://127.0.0.1:8077
```

`.env` holds what belongs to *your* drone and never goes into git: the phone id the drone
already trusts, its Wi-Fi name, and a Wi-Fi password you choose.

<table>
<tr>
<td width="50%"><img src="docs/assets/step-1-open.png" alt="The cockpit after start: sticks locked"></td>
<td width="50%"><img src="docs/assets/step-2-manual.png" alt="Manual session on, video running"></td>
</tr>
<tr>
<td valign="top"><b>1. Start.</b> Close the Hover app, switch the drone on, run <code>hoverctl fly</code>. The top bar shows battery and Bluetooth. The sticks are locked: nothing is sent.</td>
<td valign="top"><b>2. Click MANUAL CONTROL.</b> hoverctl starts the drone's Wi-Fi, joins it and opens the same session as the app's Manual Control screen. Video starts.</td>
</tr>
<tr>
<td><img src="docs/assets/takeoff.svg" alt="Press the drone's power button to take off"></td>
<td><img src="docs/assets/step-3-takeoff.png" alt="The TAKING OFF banner"></td>
</tr>
<tr>
<td valign="top"><b>3. Press the drone's power button.</b> On the floor or on your flat palm, camera facing away, 2 m clear all around.</td>
<td valign="top"><b>4. Hands off while it climbs.</b> The drone flies its own takeoff and may drift a little. Wait for FLYING MANUAL.</td>
</tr>
<tr>
<td><img src="docs/assets/step-4-fly.png" alt="Flying with the keyboard"></td>
<td><img src="docs/assets/step-6-land.png" alt="Confirming the landing"></td>
</tr>
<tr>
<td valign="top"><b>5. Fly.</b> <code>W A S D</code> to move, <code>I J K L</code> for height and turning, <b>Space = STOP</b>. <code>M</code> opens the map.</td>
<td valign="top"><b>6. Land.</b> Click LAND twice. The drone comes down by itself.</td>
</tr>
</table>

<p align="center">
  <img src="docs/assets/keys.svg" alt="Keyboard layout: WASD to move, IJKL for height and turning, Space to stop" width="100%">
</p>

## Use it from code

The web cockpit is optional. It is one client of the HTTP API; the SDK and the API work without
it.

**In Python**, in the process that owns the drone:

```python
from hoverctl.sdk import Drone, Navigator

with Drone.connect(max_speed=50) as drone:  # simulator: hoverctl.sdk.sim.connect_sim()
    drone.enter_manual()
    drone.wait_for_takeoff()  # press the drone's button
    drone.move(fwd=0.4, seconds=1.0)  # -1..1 of the speed cap
    Navigator(drone).goto(1.0, 0.0)  # metres, in the takeoff frame
    drone.take_photo()
    drone.land()
```

Leaving the `with` block always sends neutral sticks, and lands if it left with an exception.

**Over HTTP**, from any language or machine, while `hoverctl fly` (or `sim`) runs:

```bash
uv run hoverctl fly --headless                     # API only, no web page
curl localhost:8077/status
curl -XPOST localhost:8077/patrol -d '{"waypoints": [{"x": 2, "y": 0}, {"x": 2, "y": 2}], "loops": 1}'
curl -XPOST localhost:8077/stop
```

**Camera patrols** explore a room without a map, keeping away from walls with a monocular depth
model (Depth Anything V2):

```bash
uv run --extra plot python -m hoverctl.patrol.sweep --sim --sim-hall 12 8 --plot sweep.png
uv run --extra depth python -m hoverctl.patrol.sweep --dry-run     # real drone: decisions only
```

Guides: [SDK and patrols](docs/sdk.md) · [HTTP API](docs/api.md) · [Cockpit](docs/cockpit.md)

## Safety

hoverctl is careful by design, but it is hobby software flying a real aircraft.

- **STOP** (Space, the red button, `POST /stop`) puts every stick to neutral and cancels the
  autopilot at once. Keep a hand on it.
- **Dead man:** sticks go neutral 0.3 s after the last input, and on exit, Ctrl-C or a crash.
- **Interlock:** no stick packet is sent outside a Manual Control session, and non-neutral sticks
  only while the drone itself reports MANUAL.
- **Speed cap:** 60 % of the stick range unless you raise it.
- **Autopilot limits:** a geofence around the takeoff point, a maximum altitude, return home on
  low battery, land when the link or the video is lost.
- **Position is an estimate.** It drifts. The autopilot is slow on purpose; give it room.
- Fly indoors or in calm air, away from people. `--bind 0.0.0.0` lets anyone on the network fly
  the drone: the API has no authentication.

## How it works

The X1 offers three channels, and hoverctl speaks the small part of each that manual flight
needs. The details are in [docs/protocol.md](docs/protocol.md).

| Channel | Used for |
|---|---|
| Bluetooth LE | the handshake, state and telemetry at 1 Hz, starting the drone's Wi-Fi, landing |
| Wi-Fi, HTTP RPC | opening the Manual Control session, a 1 Hz heartbeat, camera and video commands |
| Wi-Fi, UDP | sticks to the drone at 30 Hz; H.264 video back at 720p, 30 fps |

```
src/hoverctl/
  ble.py  adgp.py  pbwire.py  protocol.py     the link: Bluetooth, framing, messages
  sticks.py  video.py  wlan.py                30 Hz sticks, video receiver, Wi-Fi join
  sdk/                                        Drone, Navigator, Patrol, safety, simulator, HTTP API
  patrol/                                     camera patrols: bounce, dvd, clear, sweep
  web.html  web.py                            the optional cockpit
  applog/                                     tools to capture and read the app's own traffic
examples/
  square.py                                   the SDK in 20 lines
  lost_child/                                 the hackathon mission: find a child, land on a robot
docker/                                       optional images: simulator, camera patrols
```

## Where it comes from

The **Leukerbad Robotics Hackathon 2026**, track *Resilient & Safe City*, which our team won.
The use case: a parent sends a photo of their lost child; the drone sweeps the area and
recognises the child in its video; a ground robot drives there, talks to the child and calls the
parents. The mission code is in [examples/lost_child](examples/lost_child/README.md).

- **[Rodrigo Sagastegui](https://github.com/rorosaga)**: protocol work, link layer, SDK,
  autopilot, simulator, cockpit, patrols, the mission.
- **[Andrés Gil Vicente](https://github.com/andresgilvicente)**: the first camera patrol and the
  front-distance measurement, the app-traffic capture tools, Docker, Windows support.
- **[Liam Esgueva](https://github.com/liiiaamm)**: face identification in the lost-child
  example.

And the rest of the hackathon team, who built the robot side and everything around it:
**Guillermo Ruiz de Azúa** ([@gra1111](https://github.com/gra1111)),
**Gregorio Orlando** ([@GRINGOLOCO7](https://github.com/GRINGOLOCO7)) and
**Jorge Carnicero** ([@jorgecarnicero](https://github.com/jorgecarnicero)).

Thanks to the hackathon's organisers.

## Contributing

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Reports from
flights are especially useful, including "this does not work on my X1".

```bash
uv sync
uv run ruff check . && uv run ruff format --check .
uv run pytest
```

## Licence

[MIT](LICENSE). The licence covers this code. It grants no rights to the HoverAir name, the
drone's firmware or the vendor's app.
