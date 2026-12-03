# Setup: from a new clone to the first flight

Try the simulator first: it needs none of this. `uv sync && uv run hoverctl sim`.

## What you need

- A **HoverAir X1** (the original X1; no other model was tested), charged, and the phone that is
  already paired with it in the Hover app.
- A laptop with Bluetooth and Wi-Fi: macOS (what we flew with), Linux or Windows 10+.
- [uv](https://docs.astral.sh/uv/) and `ffmpeg` (`brew install ffmpeg`, `apt install ffmpeg`,
  `winget install Gyan.FFmpeg`).
- Once: an **Android** phone with the Hover app and a USB cable, to read your phone id (step 2).

```bash
git clone https://github.com/Hackatoneros/hoverctl && cd hoverctl
uv sync                 # Python 3.11 and the two dependencies (bleak, numpy)
cp .env.example .env    # your drone's settings go here; .env is never committed
```

## 1. Know your drone

![The HoverAir X1](assets/drone.svg)

The Wi-Fi name is `HoverX1_` plus the last six digits of the serial number (printed on the
drone, and shown in the Hover app). That is `HOVERCTL_WIFI_SSID`. Step 2 prints it too.

## 2. Find your phone id (once)

The drone only answers a phone it already knows, so hoverctl introduces itself with the id your
own Hover app sends ([protocol.md](protocol.md), "Connecting over Bluetooth"). The Android app
writes that id to the system log, where `adb` can read it:

1. On the phone: enable Developer options and **USB debugging**, plug it into the laptop, accept
   the prompt. `adb devices` must list it (`brew install android-platform-tools`).
2. On the laptop: `uv run hoverctl phone-id`
3. On the phone: open the Hover app and connect to the drone. Tap **Manual Control** to see the
   Wi-Fi name as well.
4. The terminal prints the lines to paste into `.env`:

   ```
   HOVERCTL_PHONE_ID=…
   HOVERCTL_WIFI_SSID=HoverX1_…
   ```

Raw logcat can contain your account details: `phone-id` prints only these two values. If you save
a log to read it later (`hoverctl phone-id saved.log`), delete it afterwards.

We have no way to read the id from an iPhone. Pairing the drone with any Android phone once is
enough.

## 3. Choose the Wi-Fi password

The drone's Wi-Fi password is whatever the last client asked for when it started the access
point, so you choose it. Put 8 or more characters in `.env`:

```
HOVERCTL_WIFI_PASSWORD=choose-your-own
HOVERCTL_WIFI_COUNTRY=CH
```

## 4. Fly

Indoors, a clear space of 2 m around the drone, nobody under it, a fresh battery.

**Close the Hover app** (the drone takes one Bluetooth client), hold the drone's power button
until it starts, then:

```bash
uv run hoverctl fly        # then open http://127.0.0.1:8077
```

| | |
|---|---|
| **1. Wait for the link.** The top bar shows the battery and a Bluetooth age under a second. The sticks are locked: nothing is sent yet. | ![Cockpit, locked](assets/step-1-open.png) |
| **2. Click MANUAL CONTROL.** hoverctl starts the drone's Wi-Fi, joins it (your laptop loses internet), and opens the same session as the app's Manual Control screen. The chip turns to MANUAL and the video starts. | ![Manual session on](assets/step-2-manual.png) |
| **3. Press the drone's power button.** Takeoff is the one thing software cannot do on the X1. Put it on the floor or on your flat palm, camera facing away from you. | ![Press the button](assets/takeoff.svg) |
| **4. Hands off while it climbs.** The banner shows PRE-TAKEOFF, then TAKING OFF: the drone flies itself and may drift a little. | ![Taking off](assets/step-3-takeoff.png) |
| **5. Fly.** When the chip reads FLYING MANUAL the sticks are yours: `W A S D` to move, `I J K L` for height and turning, **Space = STOP**. | ![Flying](assets/step-4-fly.png) |
| **6. Land.** Click LAND twice (or `curl -XPOST localhost:8077/land`). The drone comes down by itself. | ![Confirm land](assets/step-6-land.png) |

Then try the autopilot: `M` opens the map, and

```bash
curl -XPOST localhost:8077/goto -d '{"x": 1, "y": 0}'
```

flies one metre forward ([sdk.md](sdk.md), "First flight with the SDK").

## When something does not work

| Symptom | Likely cause |
|---|---|
| `HOVERCTL_PHONE_ID is not set` | `.env` is missing, or hoverctl was started from another folder: it reads `.env` from the current one. |
| Bluetooth never connects | The Hover app is still open on a phone nearby. The drone is off or asleep. On macOS, the terminal needs the Bluetooth permission (System Settings → Privacy & Security). |
| MANUAL CONTROL fails with "join …" | The laptop did not get onto the drone's Wi-Fi. Join `HoverX1_…` by hand with your password, then click again. On macOS, turn off Auto-Join on your usual network. |
| No video | `ffmpeg` is not installed, or a firewall blocks UDP 7078 (Windows asks once: allow Python on private and public networks). |
| Sticks stay LOCKED | The drone is not in MANUAL: click MANUAL CONTROL again. Or the page lost keyboard focus: click on it. |
| The drone ignores the sticks | Open DETAILS → STICKS: `gate` must read `live`. Try `--control-source app`. |
| It will not take off | Battery too low, or the drone is in a mode that needs a person in view. Start the Manual session first. |

For anything else, `uv run hoverctl status` prints the drone's state over Bluetooth without the
cockpit.
