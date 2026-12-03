"""Draw the README's vector art (docs/assets/*.svg): `uv run python scripts/make_art.py`.

Line art in the cockpit's palette. The drone is our own wireframe model (x1_wire.py), not a
product photo. Animations are SMIL, so they loop where GitHub shows the file as an image.
"""

from pathlib import Path

import x1_wire
from x1_wire import View

ASSETS = Path(__file__).resolve().parent.parent / "docs" / "assets"
BG, PANEL, INK, MUTED, FAINT, RULE, RED = (
    "#07080b",
    "#0c0e13",
    "#e9ecf1",
    "#9199a6",
    "#5a616d",
    "#252932",
    "#b4443e",
)
MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
# Wireframe strokes, back to front: (colour, width, opacity).
WIRE = {
    "detail": (FAINT, 0.9, 1.0),
    "frame": (MUTED, 1.0, 0.95),
    "rim": (INK, 1.5, 1.0),
    "accent": (RED, 1.7, 1.0),
    "blade": (INK, 2.2, 0.9),
}
STILL_YAW_DEG = -35.0  # the three-quarter view of the still pictures
STILL_BLADES_DEG = [20.0, 75.0, 130.0, 50.0]
GOLDEN_ANGLE_DEG = 137.5  # per frame, so the turning blades never seem to stand still


def style() -> str:
    return (
        f"<style>.mono{{font-family:{MONO};letter-spacing:.12em;text-transform:uppercase}}"
        f".sans{{font-family:{SANS}}}</style>"
    )


def wire_path(name: str, data: str, animation: str = "", scale: float = 1.0) -> str:
    colour, width, opacity = WIRE[name]
    return (
        f'<path d="{data}" fill="none" stroke="{colour}" stroke-width="{width * scale:.2f}" '
        f'stroke-opacity="{opacity}" stroke-linejoin="round" stroke-linecap="round">{animation}</path>'
    )


def wire_still(view: View, highlight: str = "", weight: float = 1.0) -> str:
    """The X1 as a still wireframe, seen from the front right."""
    shapes = x1_wire.model(highlight) + x1_wire.blades(STILL_BLADES_DEG)
    return "".join(
        wire_path(name, x1_wire.path_data(shapes, name, STILL_YAW_DEG, view), scale=weight)
        for name in WIRE
    )


def wire_turntable(view: View, seconds: float, keyframes: int = 36, blade_frames: int = 168) -> str:
    """The X1 turning once around in `seconds`, its props spinning."""
    shapes, out = x1_wire.model(), []
    for name in ("detail", "frame", "rim", "accent"):
        frames = [
            x1_wire.path_data(shapes, name, STILL_YAW_DEG + 360 * step / keyframes, view)
            for step in range(keyframes + 1)
        ]
        animation = (
            f'<animate attributeName="d" dur="{seconds}s" repeatCount="indefinite" '
            f'values="{";".join(frames)}"/>'
        )
        out.append(wire_path(name, frames[0], animation))
    frames = []
    for step in range(blade_frames):
        angles = [phase + GOLDEN_ANGLE_DEG * step for phase in STILL_BLADES_DEG]
        yaw = STILL_YAW_DEG + 360 * step / blade_frames
        frames.append(x1_wire.path_data(x1_wire.blades(angles), "blade", yaw, view))
    animation = (
        f'<animate attributeName="d" dur="{seconds}s" repeatCount="indefinite" '
        f'calcMode="discrete" values="{";".join(frames)}"/>'
    )
    out.append(wire_path("blade", frames[0], animation))
    return "".join(out)


def anchor(view: View, point: x1_wire.Point) -> tuple[float, float]:
    """Where a point of the model lands in a still picture."""
    return x1_wire.project(point, STILL_YAW_DEG, view)


def defs() -> str:
    return (
        f'<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PANEL}"/>'
        f'<stop offset="1" stop-color="{PANEL}" stop-opacity="0"/></linearGradient></defs>'
    )


def floor(left: float, right: float, horizon: float, bottom: float, vanish_x: float) -> str:
    """A floor grid flown over: the cross lines move toward the viewer in a seamless loop."""
    lines, rows, steps, duration = [], 9, 12, 2.4
    depth = bottom - horizon

    def row_y(index: float) -> float:  # index 0 at the horizon, `rows` at the bottom edge
        return horizon + depth * (index / rows) ** 2.2

    for row in range(rows):
        ys = ";".join(f"{row_y(row + step / steps):.1f}" for step in range(steps + 1))
        shade = ";".join(f"{min(1.0, (row + step / steps) / 4):.2f}" for step in range(steps + 1))
        lines.append(
            f'<line x1="{left}" x2="{right}" y1="0" y2="0" stroke="{FAINT}" stroke-width="1">'
            f'<animate attributeName="y1" values="{ys}" dur="{duration}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{ys}" dur="{duration}s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="{shade}" dur="{duration}s" repeatCount="indefinite"/></line>'
        )
    for column in range(-9, 10):
        colour, opacity = (RED, 0.9) if column == 0 else (FAINT, 0.55)
        lines.append(
            f'<line x1="{vanish_x + column * 6}" y1="{horizon}" x2="{vanish_x + column * 150}" y2="{bottom}" '
            f'stroke="{colour}" stroke-opacity="{opacity}" stroke-width="1"/>'
        )
    return (
        f'<g clip-path="url(#stage-clip)">{"".join(lines)}'
        f'<rect x="{left}" y="{horizon}" width="{right - left}" height="{depth * 0.35}" fill="url(#fade)"/></g>'
    )


def chip(x: float, y: float, text: str, kind: str = "") -> tuple[str, float]:
    width = len(text) * 7.45 + 18
    fill, colour, edge = {"on": (INK, BG, INK), "warn": ("none", RED, RED)}.get(
        kind, ("none", MUTED, FAINT)
    )
    return (
        f'<rect x="{x}" y="{y}" width="{width:.0f}" height="22" fill="{fill}" stroke="{edge}"/>'
        f'<text x="{x + 9}" y="{y + 15}" class="mono" font-size="10.5" fill="{colour}">{text}</text>',
        width,
    )


def chips(x: float, y: float, items: list[tuple[str, str]]) -> str:
    out = []
    for text, kind in items:
        svg, width = chip(x, y, text, kind)
        out.append(svg)
        x += width + 6
    return "".join(out)


def hero() -> str:
    width, height, top = 1280, 520, 46
    bob = 'calcMode="spline" keyTimes="0;0.5;1" keySplines=".45 0 .55 1;.45 0 .55 1" dur="3.6s" repeatCount="indefinite"'
    view = View(cx=900, cy=252, scale=1.38, elevation_deg=30)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="hoverctl: fly the HoverAir X1 from your laptop">{style()}{defs()}'
        f'<clipPath id="stage-clip"><rect x="17" y="{16 + top}" width="{width - 34}" height="{height - 32 - top - 42}"/></clipPath>'
        f'<rect width="{width}" height="{height}" fill="{BG}"/>'
        f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" fill="{PANEL}" stroke="{INK}"/>'
        + floor(17, width - 17, 262, height - 58, view.cx)
        # top bar, like the cockpit's
        + f'<line x1="16" y1="{16 + top}" x2="{width - 16}" y2="{16 + top}" stroke="{INK}"/>'
        f'<text x="38" y="45" class="mono" font-size="13" font-weight="600" fill="{INK}" style="letter-spacing:.16em">hoverctl</text>'
        f'<text x="134" y="45" class="mono" font-size="11" fill="{FAINT}">HoverAir X1</text>'
        f'<line x1="240" y1="16" x2="240" y2="{16 + top}" stroke="{INK}"/>'
        + chips(254, 28, [("manual", "on"), ("flying manual", ""), ("unofficial", "warn")])
        + f'<line x1="{width - 250}" y1="16" x2="{width - 250}" y2="{16 + top}" stroke="{INK}"/>'
        f'<text x="{width - 232}" y="45" class="mono" font-size="11" fill="{MUTED}">bat <tspan fill="{INK}">86%</tspan></text>'
        f'<line x1="{width - 150}" y1="16" x2="{width - 150}" y2="{16 + top}" stroke="{INK}"/>'
        f'<text x="{width - 132}" y="45" class="mono" font-size="11" fill="{MUTED}">video <tspan fill="{INK}">30 fps</tspan></text>'
        # headline
        f'<text x="64" y="186" class="sans" font-size="78" font-weight="600" fill="{INK}" style="letter-spacing:-.035em">hoverctl</text>'
        f'<text x="66" y="234" class="sans" font-size="23" fill="{MUTED}">Fly the HoverAir X1 from your laptop.</text>'
        f'<text x="66" y="290" class="mono" font-size="11.5" fill="{MUTED}">Python SDK</text>'
        f'<text x="66" y="312" class="mono" font-size="11.5" fill="{MUTED}">Autopilot · simulator · HTTP API</text>'
        f'<text x="66" y="334" class="mono" font-size="11.5" fill="{MUTED}">Optional web cockpit</text>'
        f'<rect x="50" y="279" width="2" height="60" fill="{RED}"/>'
        # the drone: its shadow on the floor, and the wireframe turning as it bobs
        f'<ellipse cx="{view.cx}" cy="424" rx="170" ry="18" fill="#000" fill-opacity=".55">'
        f'<animate attributeName="rx" values="170;152;170" {bob}/><animate attributeName="fill-opacity" values=".55;.4;.55" {bob}/></ellipse>'
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -12;0 0" {bob}/>'
        + wire_turntable(view, seconds=18)
        + "</g>"
        f'<text x="{width - 38}" y="98" text-anchor="end" class="mono" font-size="10.5" fill="{MUTED}">alt <tspan fill="{INK}">2.50 m</tspan></text>'
        f'<text x="{width - 38}" y="116" text-anchor="end" class="mono" font-size="10.5" fill="{MUTED}">tilt <tspan fill="{INK}">−30°</tspan></text>'
        # bottom strip
        f'<line x1="16" y1="{height - 58}" x2="{width - 16}" y2="{height - 58}" stroke="{INK}"/>'
        f'<rect x="17" y="{height - 57}" width="{width - 34}" height="40" fill="{PANEL}"/>'
        f'<rect x="38" y="{height - 46}" width="118" height="20" fill="{INK}"/>'
        f'<text x="48" y="{height - 32}" class="mono" font-size="10.5" font-weight="600" fill="{BG}">Track winner</text>'
        f'<text x="172" y="{height - 32}" class="mono" font-size="10.5" fill="{MUTED}">Leukerbad Robotics Hackathon 2026 · Resilient &amp; Safe City</text>'
        f'<text x="{width - 38}" y="{height - 32}" text-anchor="end" class="mono" font-size="10.5" fill="{FAINT}">Not affiliated with Zero Zero Robotics</text>'
        "</svg>"
    )


def callout(
    x: float,
    y: float,
    to: tuple[float, float],
    title: str,
    note: str,
    side: str = "start",
    size: float = 1.0,
) -> str:
    text_x = x + (8 if side == "start" else -8) * size
    return (
        f'<path d="M{to[0]:.1f} {to[1]:.1f} L{x} {y}" stroke="{FAINT}"/><circle cx="{to[0]:.1f}" cy="{to[1]:.1f}" r="{2.5 * size}" fill="{INK}"/>'
        f'<text x="{text_x}" y="{y - 2}" text-anchor="{side}" class="mono" font-size="{11.5 * size}" fill="{INK}">{title}</text>'
        f'<text x="{text_x}" y="{y + 17 * size}" text-anchor="{side}" class="sans" font-size="{13.5 * size}" fill="{MUTED}">{note}</text>'
    )


def frame(width: int, height: int, label: str, body: str, label_size: float = 11) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
        f'{style()}<rect width="{width}" height="{height}" fill="{BG}"/>'
        f'<rect x="12" y="12" width="{width - 24}" height="{height - 24}" fill="{PANEL}" stroke="{INK}"/>'
        f'<text x="32" y="{30 + label_size}" class="mono" font-size="{label_size}" fill="{FAINT}">{label}</text>{body}</svg>'
    )


def anatomy() -> str:
    view = View(cx=520, cy=262, scale=2.05, elevation_deg=38)
    cage = anchor(view, (-x1_wire.WING_OUTER, -30.0, x1_wire.WING_TOP))
    prop = anchor(view, (x1_wire.PROP_X, -x1_wire.PROP_Y, x1_wire.HUB_TOP))
    battery = anchor(view, (0.0, -45.0, x1_wire.BODY_TOP))
    body = (
        wire_still(view, weight=1.15)
        + callout(262, 104, cage, "Prop cages", "Fully enclosed, fold like a book", "end")
        + callout(800, 96, prop, "Four props", "About 125 g with the battery")
        + callout(248, 196, battery, "Battery", "Swappable, at the back", "end")
        + callout(
            820, 268, anchor(view, x1_wire.MODE_BUTTON), "Mode button", "Picks the flight mode"
        )
        + callout(
            790,
            368,
            anchor(view, x1_wire.POWER_BUTTON),
            "Power button",
            "Hold: on / off. Press: take off",
        )
        + callout(650, 440, anchor(view, x1_wire.LENS), "Camera", "Tilts from +15° to −90°")
    )
    return frame(1040, 490, "The drone · HoverAir X1 · our wireframe, not a product photo", body)


def key(x: float, y: float, label: str, held: bool = False, width: float = 34) -> str:
    fill, colour, edge = (INK, BG, INK) if held else ("none", MUTED, FAINT)
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="30" fill="{fill}" stroke="{edge}"/>'
        f'<text x="{x + width / 2}" y="{y + 20}" text-anchor="middle" class="mono" font-size="12" fill="{colour}" style="letter-spacing:0">{label}</text>'
    )


def cluster(x: float, y: float, keys: str, title: str, lines: list[str]) -> str:
    up, left, down, right = keys
    out = key(x + 38, y, up) + key(x, y + 34, left) + key(x + 38, y + 34, down)
    out += key(x + 76, y + 34, right)
    out += f'<text x="{x}" y="{y - 16}" class="mono" font-size="11" fill="{INK}">{title}</text>'
    for index, line in enumerate(lines):
        out += f'<text x="{x + 132}" y="{y + 14 + index * 19}" class="sans" font-size="12.5" fill="{MUTED}">{line}</text>'
    return out


def keys() -> str:
    body = (
        cluster(
            48, 92, "WASD", "Left hand · move", ["W / S  forward / back", "A / D  left / right"]
        )
        + cluster(
            368,
            92,
            "IJKL",
            "Right hand · height and turn",
            ["I / K  up / down", "J / L  turn left / right"],
        )
        + key(690, 92, "U")
        + key(728, 92, "O")
        + f'<text x="690" y="76" class="mono" font-size="11" fill="{INK}">Camera</text>'
        f'<text x="776" y="112" class="sans" font-size="12.5" fill="{MUTED}">tilt up / down</text>'
        f'<rect x="48" y="186" width="250" height="34" fill="{RED}"/>'
        f'<text x="173" y="208" text-anchor="middle" class="mono" font-size="12" font-weight="600" fill="#fff" style="letter-spacing:.24em">Space · stop</text>'
        f'<text x="316" y="208" class="sans" font-size="12.5" fill="{MUTED}">all sticks neutral, cancels the autopilot: the drone hovers</text>'
        + key(690, 188, "M")
        + key(728, 188, "V")
        + key(766, 188, "P")
        + key(804, 188, "R")
        + f'<text x="690" y="174" class="mono" font-size="11" fill="{INK}">Map · mini video · photo · record</text>'
    )
    return frame(1040, 250, "Keys · laid out like two sticks", body)


def button_press() -> str:
    """Same shape as the cockpit screenshots (8:5), so it sits beside them at the same size."""
    view = View(cx=400, cy=206, scale=1.85, elevation_deg=38)
    button = anchor(view, x1_wire.POWER_BUTTON)
    pulse = "".join(
        f'<circle cx="{button[0]:.1f}" cy="{button[1]:.1f}" r="12" fill="none" stroke="{RED}" stroke-width="2.5">'
        f'<animate attributeName="r" values="10;58" dur="1.8s" begin="{begin}s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-opacity" values="1;0" dur="1.8s" begin="{begin}s" repeatCount="indefinite"/></circle>'
        for begin in (0, 0.9)
    )
    body = (
        '<ellipse cx="400" cy="352" rx="250" ry="16" fill="#000" fill-opacity=".5"/>'
        + wire_still(view, highlight="power", weight=1.3)
        + pulse
        + f'<text x="400" y="408" text-anchor="middle" class="mono" font-size="25" font-weight="600" fill="{INK}">Press the power button</text>'
        f'<text x="400" y="440" text-anchor="middle" class="sans" font-size="19" fill="{MUTED}">Only this button starts a takeoff. The drone then climbs by itself.</text>'
        f'<text x="400" y="470" text-anchor="middle" class="mono" font-size="14" fill="{RED}">Clear 2 m all around · nobody under it</text>'
    )
    return frame(800, 500, "Takeoff · floor or flat palm", body, label_size=15)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    pictures = {"hero": hero(), "drone": anatomy(), "keys": keys(), "takeoff": button_press()}
    for name, svg in pictures.items():
        (ASSETS / f"{name}.svg").write_text(svg + "\n", encoding="utf-8")
        print(f"docs/assets/{name}.svg  {len(svg) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
