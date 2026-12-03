# Docker

Optional. `uv sync` on the host is the simplest way to run hoverctl; the images are for trying
the simulator without installing anything, and for running the camera patrols (torch and the
depth model) next to a natively running `hoverctl fly`. By Andrés Gil Vicente.

| Image | What |
|---|---|
| `hoverctl/app` | cockpit + HTTP API + simulator (Python 3.11, bleak, numpy, pillow, ffmpeg) |
| `hoverctl/patrol` | the app image + the patrols (bounce, dvd, clear, sweep), with CPU torch and the Depth Anything V2 Metric Indoor Small model **baked in**, so it runs offline on the drone's Wi-Fi |

Nothing personal is in an image: `.dockerignore` lets only `pyproject.toml`, `README.md`,
`LICENSE` and `src/` in. Your `.env` is read at run time.

## Where each piece runs

hoverctl reaches the drone over **Bluetooth** (state, Wi-Fi start, MANUAL) and the drone's
**Wi-Fi** (sticks to UDP 19091, video pushed to UDP 7078 at the IP it announces). Docker on macOS
and Windows runs in a Linux VM: no Bluetooth, and an address the drone cannot reach. So:

| Host | Drone link (`hoverctl fly`) | Camera patrol |
|---|---|---|
| **macOS**, **Windows** | native: `uv run hoverctl fly` | native, or Docker profile `patrol` → `host.docker.internal:8077` |
| **Linux** | native, or Docker profile `drone` (host network + host BlueZ) | native, or Docker with `--network host` |
| any, no drone | Docker profile `sim` | Docker profile `sim` |

## Try it without the drone

```bash
cd docker
docker compose --profile sim up --build     # open http://localhost:8077
```

The simulator starts, a second container enters MANUAL, presses the simulated takeoff button and
flies the bounce patrol with the simulator's true wall distances. Watch it in the cockpit (`M`
for the map). `Ctrl-C` stops both.

## Camera patrol in a container, drone link on the host

```bash
uv run hoverctl fly                                   # on the host; MANUAL CONTROL, take off
cd docker
docker compose --profile patrol up --build            # dry run: prints its decisions, sends nothing
PATROL_ARGS="--stop-at 1.5 --speed 0.3" docker compose --profile patrol up
```

The first build downloads torch and the depth model (about 1 GB), with internet. After that the
image runs offline.

## Linux host: everything in containers

Join the drone's Wi-Fi on the host first (`nmcli`), with `.env` filled in at the repo root:

```bash
docker compose --profile drone up --build
docker compose run --rm --network host patrol \
    python -m hoverctl.patrol.bounce --sdk http://127.0.0.1:8077 --dry-run
```

## Test plan before a patrol flies near a wall

Do them in order; do not go on if one fails. One person on LAND, another on STOP.

| # | Test | Pass when |
|---|---|---|
| T0 | profile `sim` | bounces in the simulator and never reports a wall hit |
| T1 | Hover at about 1.5 m, camera at -30°, in front of tape marks at **3, 2 and 1 m** from a wall, patrol in `--dry-run` | the printed `front=` is within ±0.3 m of each mark |
| T2 | Fly by hand towards the wall with the patrol in `--dry-run` | it prints `-> HOVER (wall at …)` before 1.5 m, then `-> TURN`, then `-> FORWARD` when it faces open space |
| T3 | `--stop-at 1.5 --speed 0.3` from the middle of the room (3 m or more from walls) | it stops 0.5 m or more from the wall (it drifts about 0.5 m while braking), turns and goes on; 3-5 minutes without touching anything |

If T1 is off by a constant factor, fix `--hfov` or the tilt; if it is off only close to the wall,
raise `--stop-at`.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `drone not found (powered on, Hover app closed?)` | drone off, or the phone app holds the Bluetooth link: force-stop the app |
| no video after MANUAL | the host is not on `HoverX1_…`, or a firewall blocks UDP 7078 |
| patrol: `Connection refused` | `hoverctl fly` is not running on 8077 on the host; do not add `extra_hosts` (it overrides Docker Desktop's `host.docker.internal`) |
| `HOLD: …` lines in the patrol | a safety stop: not flying in MANUAL, too low, camera tilt unknown, or no fresh distance |

## What was verified

During the hackathon, on Windows 10 with Docker Desktop: the `sim` profile end to end, and the
patrol container driving a native SDK through `host.docker.internal`. The files were then adapted
to this package layout and **not rebuilt since**; the Linux `drone` profile was never verified.
If a build fails, please open an issue.
