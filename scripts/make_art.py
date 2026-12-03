"""Draw the README's vector art (docs/assets/*.svg): `uv run python scripts/make_art.py`.

Line art in the cockpit's palette. The drawings are our own sketches of an X1, not product
photos. Animations are SMIL, so they loop where GitHub shows the file as an image.
"""

import math
from pathlib import Path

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
STROKE = 'fill="none" stroke-width="1.3" vector-effect="non-scaling-stroke"'
PROPS = [(-92, -38), (-92, 38), (92, -38), (92, 38)]  # top view, +y toward the camera end
SQUASH, TURN_DEG, THICKNESS = 0.46, -24, 10


def style() -> str:
    return (
        f"<style>.mono{{font-family:{MONO};letter-spacing:.12em;text-transform:uppercase}}"
        f".sans{{font-family:{SANS}}}</style>"
    )


def drone_top(spin: bool, highlight: str = "") -> str:
    """The X1 from above: two prop cages, the body between them, the camera at the front."""
    parts = []
    for side in (-1, 1):
        x = -152 if side < 0 else 34
        parts.append(
            f'<rect x="{x}" y="-80" width="118" height="160" rx="18" fill="{PANEL}" stroke="{INK}" {STROKE[12:]}/>'
        )
        parts.append(
            f'<rect x="{x + 7}" y="-73" width="104" height="146" rx="12" fill="url(#mesh)" stroke="{FAINT}" {STROKE[12:]}/>'
        )
    for cx, cy in PROPS:
        spin_tag = (
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
            f'to="360 {cx} {cy}" dur="0.42s" repeatCount="indefinite"/>'
            if spin
            else ""
        )
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="35" stroke="{MUTED}" {STROKE}/>')
        parts.append(
            f'<g transform="rotate(35 {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="33" ry="4.5" '
            f'fill="{INK}" fill-opacity=".85"/>{spin_tag}</g>'
        )
        if spin:  # the blur of a turning prop
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="33" fill="{INK}" fill-opacity=".07"/>')
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="5" fill="{PANEL}" stroke="{INK}" {STROKE[12:]}/>'
        )
    # body, battery hatch, buttons, camera
    parts.append(
        f'<rect x="-34" y="-88" width="68" height="176" rx="15" fill="{PANEL}" stroke="{INK}" {STROKE[12:]}/>'
    )
    parts.append(f'<rect x="-22" y="-74" width="44" height="46" rx="6" stroke="{FAINT}" {STROKE}/>')
    power = RED if highlight == "power" else INK
    mode = RED if highlight == "mode" else INK
    parts.append(
        f'<circle cx="0" cy="-4" r="9" stroke="{power}" {STROKE}/><circle cx="0" cy="-4" r="3" fill="{power}"/>'
    )
    parts.append(f'<circle cx="0" cy="26" r="7" stroke="{mode}" {STROKE}/>')
    for i in range(4):
        parts.append(f'<circle cx="{-12 + i * 8}" cy="48" r="1.6" fill="{MUTED}"/>')
    parts.append(
        f'<rect x="-17" y="80" width="34" height="30" rx="7" fill="{PANEL}" stroke="{INK}" {STROKE[12:]}/>'
    )
    parts.append(
        f'<circle cx="0" cy="97" r="7" fill="{BG}" stroke="{INK}" {STROKE[12:]}/><circle cx="0" cy="97" r="2.5" fill="{RED}"/>'
    )
    return "".join(parts)


def drone(cx: float, cy: float, scale: float = 1.0, spin: bool = True, highlight: str = "") -> str:
    """The X1 seen from the front and above, hovering at (cx, cy)."""
    project = f"scale({scale} {scale * SQUASH}) rotate({TURN_DEG})"
    underside = (
        f'<g transform="translate(0 {THICKNESS * scale}) {project}" opacity=".55">'
        f'<rect x="-152" y="-80" width="118" height="160" rx="18" stroke="{FAINT}" {STROKE}/>'
        f'<rect x="34" y="-80" width="118" height="160" rx="18" stroke="{FAINT}" {STROKE}/>'
        f'<rect x="-34" y="-88" width="68" height="176" rx="15" stroke="{FAINT}" {STROKE}/></g>'
    )
    return f'<g transform="translate({cx} {cy})">{underside}<g transform="{project}">{drone_top(spin, highlight)}</g></g>'


def defs() -> str:
    return (
        f'<defs><pattern id="mesh" width="11" height="11" patternUnits="userSpaceOnUse">'
        f'<path d="M11 0H0V11" fill="none" stroke="{RULE}" stroke-width="1"/></pattern>'
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/>'
        f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient></defs>'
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
        x_bottom = vanish_x + column * 150
        colour, opacity = (RED, 0.9) if column == 0 else (FAINT, 0.55)
        lines.append(
            f'<line x1="{vanish_x + column * 6}" y1="{horizon}" x2="{x_bottom}" y2="{bottom}" '
            f'stroke="{colour}" stroke-opacity="{opacity}" stroke-width="1"/>'
        )
    return (
        f'<g clip-path="url(#floor-clip)">{"".join(lines)}'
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
    dx, dy = 905, 232
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="hoverctl: fly the HoverAir X1 from your laptop">{style()}{defs()}'
        f'<clipPath id="floor-clip"><rect x="1" y="{top}" width="{width - 2}" height="{height - top - 43}"/></clipPath>'
        f'<rect width="{width}" height="{height}" fill="{BG}"/>'
        f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" fill="{PANEL}" stroke="{INK}"/>'
        + floor(17, width - 17, 250, height - 58, dx).replace(
            "url(#floor-clip)", "url(#stage-clip)"
        )
        + f'<clipPath id="stage-clip"><rect x="17" y="{16 + top}" width="{width - 34}" height="{height - 32 - top - 42}"/></clipPath>'
        # top bar, like the cockpit's
        f'<line x1="16" y1="{16 + top}" x2="{width - 16}" y2="{16 + top}" stroke="{INK}"/>'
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
        # the drone: shadow on the floor, camera beam, and the X1 itself bobbing
        f'<ellipse cx="{dx}" cy="408" rx="120" ry="15" fill="#000" fill-opacity=".55">'
        f'<animate attributeName="rx" values="120;104;120" {bob}/><animate attributeName="fill-opacity" values=".55;.4;.55" {bob}/></ellipse>'
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -12;0 0" {bob}/>'
        f'<path d="M{dx - 12} {dy + 46} L{dx - 150} 430 L{dx + 60} 430 Z" fill="url(#beam)"/>'
        + drone(dx, dy)
        + f'<path d="M{dx + 162} {dy - 40} h44" stroke="{FAINT}"/>'
        f'<text x="{dx + 212}" y="{dy - 36}" class="mono" font-size="10.5" fill="{MUTED}">alt <tspan fill="{INK}">2.50 m</tspan></text>'
        f'<text x="{dx + 212}" y="{dy - 18}" class="mono" font-size="10.5" fill="{MUTED}">tilt <tspan fill="{INK}">−30°</tspan></text></g>'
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
    x: float, y: float, to_x: float, to_y: float, title: str, note: str, anchor: str = "start"
) -> str:
    return (
        f'<path d="M{to_x} {to_y} L{x} {y}" stroke="{FAINT}"/><circle cx="{to_x}" cy="{to_y}" r="2.5" fill="{INK}"/>'
        f'<text x="{x + (8 if anchor == "start" else -8)}" y="{y - 2}" text-anchor="{anchor}" class="mono" font-size="11" fill="{INK}">{title}</text>'
        f'<text x="{x + (8 if anchor == "start" else -8)}" y="{y + 15}" text-anchor="{anchor}" class="sans" font-size="12.5" fill="{MUTED}">{note}</text>'
    )


def frame(width: int, height: int, label: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
        f'{style()}{defs()}<rect width="{width}" height="{height}" fill="{BG}"/>'
        f'<rect x="12" y="12" width="{width - 24}" height="{height - 24}" fill="{PANEL}" stroke="{INK}"/>'
        f'<text x="32" y="42" class="mono" font-size="11" fill="{FAINT}">{label}</text>{body}</svg>'
    )


def point(cx: float, cy: float, x: float, y: float, scale: float = 1.0) -> tuple[float, float]:
    """Where the top-view point (x, y) of drone() lands on the page."""
    turn = math.radians(TURN_DEG)
    return (
        cx + scale * (x * math.cos(turn) - y * math.sin(turn)),
        cy + scale * SQUASH * (x * math.sin(turn) + y * math.cos(turn)),
    )


def anatomy() -> str:
    cx, cy, scale = 500, 215, 1.25
    power, mode = point(cx, cy, 0, -4, scale), point(cx, cy, 0, 26, scale)
    camera, cage = point(cx, cy, 0, 97, scale), point(cx, cy, -140, -40, scale)
    prop = point(cx, cy, 92, -38, scale)
    body = (
        drone(cx, cy, scale, spin=False)
        + callout(250, 100, *cage, "Prop cages", "Fully enclosed: it folds like a book", "end")
        + callout(790, 92, *prop, "Four props", "About 125 g with the battery")
        + callout(790, 196, *power, "Power button", "Hold: on / off. Press: take off")
        + callout(790, 262, *mode, "Mode button", "Picks the flight mode on the drone")
        + callout(270, 340, *camera, "Camera", "Tilts from +15° to −90°", "end")
    )
    return frame(1040, 400, "The drone · HoverAir X1 · our sketch, not a product photo", body)


def key(x: float, y: float, label: str, held: bool = False, width: float = 34) -> str:
    fill, colour, edge = (INK, BG, INK) if held else ("none", MUTED, FAINT)
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="30" fill="{fill}" stroke="{edge}"/>'
        f'<text x="{x + width / 2}" y="{y + 20}" text-anchor="middle" class="mono" font-size="12" fill="{colour}" style="letter-spacing:0">{label}</text>'
    )


def cluster(x: float, y: float, keys: str, title: str, lines: list[str]) -> str:
    up, left, down, right = keys
    out = (
        key(x + 38, y, up)
        + key(x, y + 34, left)
        + key(x + 38, y + 34, down)
        + key(x + 76, y + 34, right)
    )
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
    cx, cy = 300, 190
    px, py = point(cx, cy, 0, -4)
    ring = (
        f'<circle cx="{px}" cy="{py}" r="10" fill="none" stroke="{RED}" stroke-width="1.5">'
        f'<animate attributeName="r" values="8;30" dur="1.6s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>'
    )
    body = (
        f'<ellipse cx="{cx}" cy="300" rx="150" ry="14" fill="#000" fill-opacity=".5"/>'
        f'<line x1="60" y1="300" x2="540" y2="300" stroke="{RULE}"/>'
        + drone(cx, cy, 1.0, spin=False, highlight="power")
        + ring
        + callout(
            560,
            96,
            px,
            py,
            "Press the power button",
            "Software cannot start the takeoff: only this button does",
        )
        + f'<text x="568" y="190" class="mono" font-size="11" fill="{INK}">Then it climbs by itself</text>'
        f'<text x="568" y="212" class="sans" font-size="12.5" fill="{MUTED}">pre-takeoff  →  taking off (about 2 s)  →  flying manual</text>'
        f'<text x="568" y="232" class="sans" font-size="12.5" fill="{MUTED}">Your sticks unlock when the cockpit says FLYING MANUAL.</text>'
        f'<text x="568" y="276" class="mono" font-size="11" fill="{RED}">Clear 2 m all around · nobody under it</text>'
    )
    return frame(1040, 350, "Takeoff · on the floor or on your flat palm, camera facing away", body)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, svg in (
        ("hero", hero()),
        ("drone", anatomy()),
        ("keys", keys()),
        ("takeoff", button_press()),
    ):
        (ASSETS / f"{name}.svg").write_text(svg + "\n", encoding="utf-8")
        print(f"docs/assets/{name}.svg  {len(svg) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
