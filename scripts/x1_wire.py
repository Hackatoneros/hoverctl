"""A 3D wireframe of the HoverAir X1, drawn from primitives, and its projection to SVG paths.

Our own model for the pictures, roughly to scale, not a CAD file. Millimetres: x to the drone's
right, y forward (the camera end), z up.
"""

import math
from dataclasses import dataclass

Point = tuple[float, float, float]
Shape = tuple[str, list[Point], bool]  # (style, points, closed)

BODY_HALF_WIDTH, BODY_BACK, BODY_FRONT, BODY_BOTTOM, BODY_TOP = 19.0, -74.0, 72.0, 4.0, 28.0
WING_INNER, WING_OUTER, WING_HALF_LENGTH, WING_BOTTOM, WING_TOP = 25.0, 108.0, 68.0, 2.0, 24.0
WING_OUTER_RADIUS, WING_INNER_RADIUS, STRUTS_PER_WING = 26.0, 6.0, 22
PROP_X, PROP_Y, PROP_Z, PROP_RADIUS, GUARD_RADIUS = 66.5, 34.0, 20.0, 27.0, 31.0
HUB_RADIUS, HUB_BOTTOM, HUB_TOP = 8.0, 6.0, 18.0
CAMERA_HALF_WIDTH, CAMERA_FRONT, CAMERA_BOTTOM, CAMERA_TOP = 11.0, 85.0, -9.0, 12.0
POWER_BUTTON: Point = (0.0, 48.0, BODY_TOP)
MODE_BUTTON: Point = (0.0, 27.0, BODY_TOP)
LENS: Point = (0.0, CAMERA_FRONT, 1.5)
BATTERY_SEAM_Y = -8.0
PROP_CENTRES = [(-PROP_X, -PROP_Y), (-PROP_X, PROP_Y), (PROP_X, -PROP_Y), (PROP_X, PROP_Y)]
CENTRE_Z = 14.0  # the model turns and is placed around this height


@dataclass(frozen=True)
class View:
    """Where the model lands on the page: its centre, pixels per mm, and the camera's place."""

    cx: float
    cy: float
    scale: float
    elevation_deg: float = 34.0
    distance_mm: float = 800.0  # smaller = stronger perspective


def project(point: Point, yaw_deg: float, view: View) -> tuple[float, float]:
    x, y, z = point
    yaw, elevation = math.radians(yaw_deg), math.radians(view.elevation_deg)
    across = x * math.cos(yaw) - y * math.sin(yaw)
    toward = x * math.sin(yaw) + y * math.cos(yaw)
    up = z - CENTRE_Z
    depth = toward * math.cos(elevation) + up * math.sin(elevation)
    zoom = view.scale * view.distance_mm / (view.distance_mm - depth)
    return (
        view.cx + across * zoom,
        view.cy + (toward * math.sin(elevation) - up * math.cos(elevation)) * zoom,
    )


def _arc(cx: float, cy: float, radius: float, start: float, end: float, z: float, steps: int):
    return [
        (
            cx + radius * math.cos(math.radians(start + (end - start) * step / steps)),
            cy + radius * math.sin(math.radians(start + (end - start) * step / steps)),
            z,
        )
        for step in range(steps + 1)
    ]


def _ring(cx: float, cy: float, radius: float, z: float, steps: int = 20) -> list[Point]:
    return _arc(cx, cy, radius, 0, 360, z, steps)[:-1]


def _outline(x0, x1, y0, y1, radii, z, steps=4) -> list[Point]:
    """A rectangle with one corner radius each, from (x0, y0) anticlockwise seen from above."""
    r0, r1, r2, r3 = radii
    return (
        _arc(x0 + r0, y0 + r0, r0, 180, 270, z, steps)
        + _arc(x1 - r1, y0 + r1, r1, 270, 360, z, steps)
        + _arc(x1 - r2, y1 - r2, r2, 0, 90, z, steps)
        + _arc(x0 + r3, y1 - r3, r3, 90, 180, z, steps)
    )


def _along(outline: list[Point], count: int) -> list[Point]:
    """`count` points spread evenly along a closed outline."""
    corners = outline + [outline[0]]
    lengths = [math.dist(a, b) for a, b in zip(corners, corners[1:], strict=False)]
    step, points, walked, index = sum(lengths) / count, [], 0.0, 0
    for number in range(count):
        target = number * step
        while walked + lengths[index] < target:
            walked += lengths[index]
            index += 1
        part = (target - walked) / lengths[index]
        a, b = corners[index], corners[index + 1]
        points.append(tuple(a[axis] + (b[axis] - a[axis]) * part for axis in range(3)))
    return points


def _at(point: Point, z: float) -> Point:
    return (point[0], point[1], z)


def _mirror(shapes: list[Shape]) -> list[Shape]:
    return [(style, [(-x, y, z) for x, y, z in points], closed) for style, points, closed in shapes]


def _body(highlight: str) -> list[Shape]:
    top = _outline(-BODY_HALF_WIDTH, BODY_HALF_WIDTH, BODY_BACK, BODY_FRONT, (7, 7, 7, 7), BODY_TOP)
    shapes: list[Shape] = [
        ("rim", top, True),
        ("frame", [_at(point, BODY_BOTTOM) for point in top], True),
    ]
    corner_ends = (0, 4, 5, 9, 10, 14, 15, 19)  # where each rounded corner starts and ends
    shapes += [("frame", [top[i], _at(top[i], BODY_BOTTOM)], False) for i in corner_ends]
    seam = [
        (-BODY_HALF_WIDTH, BATTERY_SEAM_Y, BODY_TOP),
        (BODY_HALF_WIDTH, BATTERY_SEAM_Y, BODY_TOP),
    ]
    shapes.append(("detail", seam, False))
    shapes.append(("detail", [_at(seam[0], BODY_BOTTOM), seam[0]], False))
    shapes.append(("detail", [_at(seam[1], BODY_BOTTOM), seam[1]], False))
    power = "accent" if highlight == "power" else "rim"
    mode = "accent" if highlight == "mode" else "rim"
    shapes.append((power, _ring(*POWER_BUTTON[:2], 8.0, BODY_TOP, 16), True))
    shapes.append((power, _ring(*POWER_BUTTON[:2], 4.5, BODY_TOP, 10), True))
    shapes.append((mode, _ring(*MODE_BUTTON[:2], 3.6, BODY_TOP, 8), True))
    for column in range(5):  # the mode lights
        shapes.append(("detail", _ring(-12 + column * 6, 13.0, 1.5, BODY_TOP, 4), True))
    for column in range(4):  # the battery lights
        shapes.append(("detail", _ring(-6 + column * 4, -67.0, 1.0, BODY_TOP, 4), True))
    shapes.append(
        ("rim", [(-7.0, BODY_FRONT, 10.0), (7.0, BODY_FRONT, 10.0)], False)
    )  # status light
    return shapes


def _camera() -> list[Shape]:
    corners = [(-CAMERA_HALF_WIDTH, CAMERA_BOTTOM), (CAMERA_HALF_WIDTH, CAMERA_BOTTOM)]
    corners += [(CAMERA_HALF_WIDTH, CAMERA_TOP), (-CAMERA_HALF_WIDTH, CAMERA_TOP)]
    front = [(x, CAMERA_FRONT, z) for x, z in corners]
    back = [(x, BODY_FRONT, z) for x, z in corners]
    shapes: list[Shape] = [("rim", front, True), ("frame", back, True)]
    shapes += [("frame", [a, b], False) for a, b in zip(front, back, strict=True)]
    for radius, style, steps in ((7.0, "rim", 14), (3.2, "accent", 8)):
        lens = [
            (
                LENS[0] + radius * math.cos(math.radians(360 * step / steps)),
                CAMERA_FRONT,
                LENS[2] + radius * math.sin(math.radians(360 * step / steps)),
            )
            for step in range(steps)
        ]
        shapes.append((style, lens, True))
    return shapes


def _right_wing() -> list[Shape]:
    radii = (WING_INNER_RADIUS, WING_OUTER_RADIUS, WING_OUTER_RADIUS, WING_INNER_RADIUS)
    top = _outline(WING_INNER, WING_OUTER, -WING_HALF_LENGTH, WING_HALF_LENGTH, radii, WING_TOP, 5)
    shapes: list[Shape] = [
        ("rim", top, True),
        ("frame", [_at(point, WING_BOTTOM) for point in top], True),
    ]
    shapes += [
        ("detail", [_at(point, WING_BOTTOM), _at(point, WING_TOP)], False)
        for point in _along(top, STRUTS_PER_WING)
    ]
    for z in (WING_TOP, WING_BOTTOM):  # the bar between the two props
        shapes.append(("frame", [(WING_INNER, 0.0, z), (WING_OUTER, 0.0, z)], False))
    for y in (-42.0, 42.0):  # hinges to the body
        shapes.append(("frame", [(BODY_HALF_WIDTH, y, 16.0), (WING_INNER, y, 16.0)], False))
    for y in (-PROP_Y, PROP_Y):
        shapes.append(("frame", _ring(PROP_X, y, GUARD_RADIUS, WING_TOP), True))
        shapes.append(("frame", _ring(PROP_X, y, HUB_RADIUS, HUB_TOP, 10), True))
        shapes.append(("detail", _ring(PROP_X, y, HUB_RADIUS, HUB_BOTTOM, 10), True))
        for spoke in range(3):
            for offset, hub_z, rim_z, style in (
                (90, HUB_TOP, WING_TOP, "frame"),
                (30, HUB_BOTTOM, WING_BOTTOM, "detail"),
            ):
                angle = math.radians(offset + 120 * spoke)
                direction = (math.cos(angle), math.sin(angle))
                hub = (PROP_X + HUB_RADIUS * direction[0], y + HUB_RADIUS * direction[1], hub_z)
                rim = (PROP_X + GUARD_RADIUS * direction[0], y + GUARD_RADIUS * direction[1], rim_z)
                shapes.append((style, [hub, rim], False))
            angle = math.radians(45 + 120 * spoke)
            foot = (PROP_X + HUB_RADIUS * math.cos(angle), y + HUB_RADIUS * math.sin(angle))
            shapes.append(("detail", [(*foot, HUB_BOTTOM), (*foot, HUB_TOP)], False))
    return shapes


def model(highlight: str = "") -> list[Shape]:
    """The X1 without its blades. `highlight`: "power" or "mode" draws that button in red."""
    wing = _right_wing()
    return _body(highlight) + _camera() + wing + _mirror(wing)


def blades(angles_deg: list[float]) -> list[Shape]:
    """One two-bladed prop per motor, each turned to its angle."""
    shapes: list[Shape] = []
    for (cx, cy), angle_deg in zip(PROP_CENTRES, angles_deg, strict=True):
        angle = math.radians(angle_deg)
        reach = (PROP_RADIUS * math.cos(angle), PROP_RADIUS * math.sin(angle))
        tip_a, tip_b = (
            (cx - reach[0], cy - reach[1], PROP_Z),
            (cx + reach[0], cy + reach[1], PROP_Z),
        )
        shapes.append(("blade", [tip_a, tip_b], False))
    return shapes


def path_data(shapes: list[Shape], style: str, yaw_deg: float, view: View) -> str:
    """The SVG path of every shape of one style. Same commands at every yaw, so it can animate."""
    parts = []
    for shape_style, points, closed in shapes:
        if shape_style != style:
            continue
        flat = " ".join(f"{x:.1f} {y:.1f}" for x, y in (project(p, yaw_deg, view) for p in points))
        parts.append(f"M{flat}{'Z' if closed else ''}")
    return "".join(parts)
