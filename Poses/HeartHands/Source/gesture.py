"""Arm projections in shirt space. Draw the left side on screen, mirror the rig."""

from math import atan2, cos, degrees, hypot, radians, sin, tan

from fingers import hand
from motion import sample, smooth
from outfit import COOL, EDGE, WHITE
from rig import bez, keys, line, oval, sun

# Frame, elbow, wrist, angle of the palm, size of the palm.
# The wrist travels in front of the elbow as the fingers turn towards one another.
MARKS = [
    (0, 186, 272, 182, 321, 92, 94),
    (10, 184, 273, 180, 322, 94, 94),
    (20, 177, 274, 186, 314, 76, 96),
    (33, 165, 275, 199, 287, 34, 99),
    (44, 163, 273, 201, 260, 5, 100),
    (56, 171, 271, 211, 253, 0, 100),
    (75, 172, 269, 211, 251, 0, 100),
    (96, 171, 271, 211, 253, 0, 100),
    (117, 172, 270, 211, 252, 0, 100),
    (132, 171, 271, 211, 253, 0, 100),
    (143, 164, 274, 199, 262, 7, 100),
    (154, 169, 275, 196, 293, 43, 98),
    (170, 185, 273, 180, 323, 96, 94),
    (180, 186, 272, 182, 321, 92, 94),
]
SHOULDER = (209, 224)


def solve(side):
    channels = {
        name: [] for name in ("upper", "length", "elbow", "shape", "direction", "wrist", "angle", "size")
    }
    times = sorted({row[0] for row in MARKS} | set(range(0, 57, 3)) | set(range(132, 181, 3)))
    for t in times:
        # Let one side trail the other until both fingertips are touching.
        delay = sample([(0, 0), (26, 2), (56, 0), (132, 0), (151, 1.5), (180, 0)], t)[0] if side == "R" else 0
        x, y, wx, wy, angle, size = sample(MARKS, t - delay)
        dx, dy = x - SHOULDER[0], y - SHOULDER[1]
        upper, lower = atan2(-dx, dy), atan2(wy - y, wx - x)
        length = hypot(dx, dy)
        values = {
            "upper": degrees(upper),
            "length": (100, 100 * length / 58),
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
    p = s.layer(
        "Sleeve " + side, parent, (209, 0), at=(0, SHOULDER[1]), scale=tracks["length"], turn=tracks["upper"]
    )
    smooth(s.current, "s", "r")
    p("outline", EDGE, "190 40 C189 6 193 -15 211 -15 C227 -15 229 14 228 40 C217 36 201 36 190 40")
    p(
        "cotton",
        line((192, 20), (226, 23), "D6D9E3", WHITE, "F2F3F8", "BCBECC"),
        "193 36 C192 9 195 -12 211 -12 C225 -12 226 15 225 36 C216 33 202 33 193 36",
    )
    p("crease", COOL, "206 33 C218 31 220 20 224 12 225 35")
    p("stitch", COOL, "193 32 C203 28 216 29 225 32 C214 31 206 30 193 33")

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
    lift = [(t, wy - 253) for t, _, _, _, wy, _, _ in MARKS if 56 <= t <= 132]
    beat = [(0, 0.1), (60, 0.1), (74, 88), (89, 68), (107, 90), (119, 76), (130, 0.1), (180, 0.1)]
    p = s.layer(
        "Ruby heart",
        "Orbit breath",
        (256, 242),
        at=[(t, (0, y + 2)) for t, y in lift],
        scale=[(t, (k, k)) for t, k in beat],
        opacity=[(0, 0), (60, 0), (65, 100), (125, 100), (130, 0), (180, 0)],
    )
    p(
        "rim",
        "901126",
        "256 260 C251 255 236 247 236 236 C236 225 249 221 256 230 "
        "C263 221 276 225 276 236 C276 247 261 255 256 260",
    )
    p(
        "candy",
        sun((249, 231), (257, 256), "FF8E78", "FF3842", "EA1029", "AD0723"),
        "256 257 C250 252 238 245 238 236 C238 226 250 224 256 233 "
        "C262 224 274 226 274 236 C274 245 262 252 256 257",
    )
    p("bounce", "FF6D58", "269 245 C266 250 259 254 256 256 251 252 C257 255 263 249 269 245")
    p("shine", "FFF4DC", "241 235 C241 230 248 227 250 231 C250 233 246 231 244 236 C243 238 241 237 241 235")
    p("glint", "FFB9A5", oval(266, 231, 3, 1.6))
