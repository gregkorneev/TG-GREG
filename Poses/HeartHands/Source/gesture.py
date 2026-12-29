"""Arm projections in shirt space. Draw the left side on screen, mirror the rig."""

from math import atan2, cos, degrees, hypot, radians, sin, tan

from fingers import hand
from motion import sample, smooth
from outfit import sleeve
from rig import bez, keys, line, oval, sun

# Frame, elbow, wrist, angle of the palm, size of the palm.
# Once the fingertips touch, keep the wrists 52 units off centre.
# Only the camera moves closer. The hands stay at chest level.
MARKS = [
    (0, 186, 272, 182, 321, 92, 94),
    (10, 184, 273, 180, 322, 94, 94),
    (20, 177, 274, 186, 314, 76, 96),
    (33, 162, 277, 194, 289, 28, 99),
    (44, 158, 276, 193, 265, 5, 100),
    (56, 165, 276, 204, 261, 0, 100),
    (75, 167, 274, 204, 259, 0, 100),
    (96, 166, 276, 204, 261, 0, 100),
    (117, 167, 275, 204, 260, 0, 100),
    (132, 165, 276, 204, 261, 0, 100),
    (143, 159, 277, 192, 267, 7, 100),
    (154, 166, 278, 192, 294, 36, 98),
    (170, 185, 273, 180, 323, 96, 94),
    (180, 186, 272, 182, 321, 92, 94),
]
# The shoulders ease outward before the elbows, then settle forward.
SLEEVE_MARKS = {row[0] for row in MARKS}
SOCKETS = [
    (0, 207, 225),
    (10, 207, 226),
    (31, 201, 220),
    (45, 202, 221),
    (57, 205, 222),
    (76, 205, 221),
    (96, 205, 222),
    (117, 205, 221),
    (132, 205, 222),
    (145, 202, 221),
    (167, 207, 226),
    (180, 207, 225),
]


def solve(side):
    channels = {name: [] for name in ("sleeve", "elbow", "shape", "direction", "wrist", "angle", "size")}
    times = sorted(SLEEVE_MARKS | set(range(0, 57, 3)) | set(range(132, 181, 3)))
    for t in times:
        # Let one side trail the other until both fingertips are touching.
        delay = sample([(0, 0), (26, 2), (56, 0), (132, 0), (151, 1.5), (180, 0)], t)[0] if side == "R" else 0
        x, y, wx, wy, angle, size = sample(MARKS, t - delay)
        sx, sy = sample(SOCKETS, t - delay)
        dx, dy = x - sx, y - sy
        upper, lower = atan2(-dx, dy), atan2(wy - y, wx - x)
        length = hypot(dx, dy)
        values = {
            "sleeve": (x - dx * 0.36, y - dy * 0.36, dy / length, -dx / length, 225 - sy),
            "elbow": (x, y),
            "shape": (hypot(wx - x, wy - y), upper - lower, length),
            "direction": degrees(lower),
            "wrist": (wx, wy),
            "angle": angle,
            "size": (size, size),
        }
        for name, value in values.items():
            if isinstance(value, float):
                value = round(value, 3)
            channels[name].append((t, value))
    return channels


def outline(wrist, phi, length, inset):
    """Sweep from the tee hem around the outside elbow. The inner fold
    disappears behind the forearm as it comes up in front of the sleeve."""
    reach = length * 0.36
    bend = radians(90) + phi
    if inset is None:
        return [
            (1, -8),
            (0.22 * wrist, -14, 0.65 * wrist, -9, wrist - 6, -8),
            (0.61 * wrist, -7, 0.28 * wrist, -11, 1, -8),
        ]
    radius = 15 - inset
    tip = 11.5 - inset
    handle = radius * 4 / 3 * tan(bend / 4)
    inside = min(radius * tan(bend / 2), reach - 3)
    # At deep bends the forearm occludes the inner edge of the upper arm.
    end = max(-radius, min(radius, (radius - reach * cos(phi)) / max(0.01, sin(phi)))) if phi > 0 else -radius

    def upper(along, out):
        return (along * sin(phi) - out * cos(phi), -along * cos(phi) - out * sin(phi))

    return [
        upper(reach, radius),
        (*upper(reach * 0.6, radius), *upper(reach * 0.34, radius), *upper(0, radius)),
        (*upper(-handle, radius), -handle, radius, 0, radius),
        (0.39 * wrist, radius + 2, 0.75 * wrist, tip, wrist, tip),
        (wrist, -tip),
        (0.8 * wrist, -tip, inside + 0.24 * (wrist - inside), -radius, inside + 2, -radius),
        (inside, -radius, *upper(inside, end), *upper(reach, end)),
    ]


def arm(s, side):
    parent = "Orbit arm " + side
    s.layer(parent, "Orbit breath", (256, 250), scale=(100 if side == "L" else -100, 100))
    tracks = solve(side)
    sleeve(s, side, parent, [(t, pose) for t, pose in tracks["sleeve"] if t in SLEEVE_MARKS or t % 6 == 0])

    p = s.layer("Forearm " + side, parent, (0, 0), at=tracks["elbow"], turn=tracks["direction"])
    smooth(s.current, "r", "p")
    skin = line((10, -24), (10, 15), "CF662A", "FFCF8B", "FFC17D", "EC873C")
    for name, ink, inset in (("edge", "914318", 0), ("skin", skin, 2.6), ("glint", "FFDEA5", None)):

        def contour(pose, margin=inset):
            return outline(*pose, margin)

        p(name, ink, contour(tracks["shape"][0][1]))
        path = s.current["shapes"][0]["it"][0]
        path["ks"] = keys(tracks["shape"], lambda value: [bez(contour(value))])
        smooth({"ks": path}, "ks")
    p = s.layer(
        "Palm " + side, parent, (0, 0), at=tracks["wrist"], turn=tracks["angle"], scale=tracks["size"]
    )
    smooth(s.current, "s", "r", "p")
    hand(p)


def arms(s):
    for side in ("L", "R"):
        arm(s, side)


def heart(s):
    # While the hands touch, keep the heart anchored to the wrist heights.
    pivot_y = 242
    lift = [(t, (0, wy - 9 - pivot_y)) for t, _, _, _, wy, _, _ in MARKS if 56 <= t <= 132]
    beat = [(0, 0.1), (60, 0.1), (74, 133), (89, 117), (107, 135), (119, 121), (130, 0.1), (180, 0.1)]
    p = s.layer(
        "Ruby heart",
        "Orbit breath",
        (256, pivot_y),
        at=lift,
        scale=[(t, (k, round(k * .89, 2))) for t, k in beat],
        opacity=[(0, 0), (60, 0), (65, 100), (125, 100), (130, 0), (180, 0)],
    )
    smooth(s.current, "p")
    p(
        "rim",
        "901126",
        "256 260 C251 255 236 247 236 236 C236 224 249 221 256 232 "
        "C263 221 276 224 276 236 C276 247 261 255 256 260",
    )
    p(
        "candy",
        sun((249, 231), (257, 256), "FF715E", "FF2035", "ED0026", "B00020"),
        "256 257 C250 252 238 245 238 236 C238 225 250 224 256 235 "
        "C262 224 274 225 274 236 C274 245 262 252 256 257",
    )
    p("bounce", "FF6D58", "269 245 C266 250 259 254 256 256 251 252 C257 255 263 249 269 245")
    p("shine", "FFF4DC", "241 235 C241 230 248 227 250 231 C250 233 246 231 244 236 C243 238 241 237 241 235")
    p("glint", "FFB9A5", oval(266, 231, 3, 1.6))
