"""GREG's two articulated sleeves. Joint coordinates are local to his jacket."""
from math import acos, atan2, cos, degrees, hypot, radians, sin
from typing import NamedTuple

from motion import sample, smooth
from rig import fixed, keys, line, sun

ORIGIN = (74, 21)
SCALE = .95
SHOULDER = (309, 246)
LENGTH = 70
# Frame, horizontal lean and rise of the jacket, in jacket coordinates.
LEAN = [(0, 0, 0), (12, -1, 2), (33, -4, -3), (54, -4, 3),
        (66, -3, 2), (98, 2, -1), (122, 1, 0), (156, -3, 2),
        (163, -3, 3), (180, 0, 0)]
# Shoulder, forearm and mitten offsets from the seated grip, then visible
# forearm length. The forearm points towards the camera halfway through the arc.
RELEASE = [(66, 0, 0, 0, 70), (74, -1, 6, 3, 61), (82, 0, 33, 26, 40),
           (90, 5, 70, 65, 39), (103, 10, 104, 112, 54), (112, 9, 102, 113, 53),
           (119, 9, 101, 111, 53), (129, 5, 72, 82, 40), (139, 0, 28, 40, 45),
           (149, 0, 4, 8, 64), (156, 0, 0, 0, 70)]


class Arm(NamedTuple):
    shoulder: float
    elbow: float
    wrist: float
    length: float


def pose(t, height, dx, dy):
    # Keep the same point of the mitten against the lower ray as the star rises.
    turn = (215-height)*.45
    c, s = cos(radians(turn)), sin(radians(turn))
    x = (284 + 23*(c-s) - ORIGIN[0])/SCALE - SHOULDER[0] - dx
    y = (height + 19 + 23*(c+s) - ORIGIN[1])/SCALE - SHOULDER[1] - dy
    # The two equal bones form an isosceles triangle, with the elbow below the wrist.
    axis = degrees(atan2(y, x)) % 360
    bend = degrees(acos(hypot(x, y)/(2*LENGTH)))
    reach, lift, roll, length = sample(RELEASE, t)
    upper = axis - bend + reach
    lower = axis + bend + lift
    # Unwrap the mitten angle to keep local rotations continuous across zero.
    wrist = 360 + turn + roll
    return Arm(*(round(v, 3) for v in (upper, lower-upper, wrist-lower, length)))


def prepare(layers, stars):
    jacket = layers["Jacket"]["ks"]
    x, y, _ = jacket["a"]["k"]
    positions, arms = [], []
    for t, height in stars:
        dx, dy = sample(LEAN, t)
        positions.append((t, [round(x+dx, 2), round(y+dy, 2), 0]))
        arms.append((t, pose(t, height, dx, dy)))
    jacket["p"] = keys(positions)
    jacket["r"] = fixed(0)
    jacket["s"] = fixed([100, 100, 100])
    smooth(layers["Jacket"], "p")

    # The free arm balances the reach. Its mitten follows the elbow a little later.
    sleeve = layers["Sleeves"]["ks"]
    sleeve["a"] = sleeve["p"] = fixed([400, 240, 0])
    sleeve["r"] = keys([(0, 0), (14, 1), (35, -3), (58, 2), (73, 1),
                        (97, -3), (119, -2), (155, 2), (180, 0)])
    layers["Right mitten"]["parent"] = "Sleeves"
    layers["Right mitten"]["ks"]["r"] = keys([
        (0, 0), (16, -2), (39, 6), (61, -2), (76, 0), (103, 20),
        (124, 16), (159, -3), (180, 0)])
    return arms


def upper_arm(scene, arms):
    sleeve(scene.layer("GREG upper sleeve", "Jacket", pivot=(0, 0), at=SHOULDER,
                       turn=[(t, arm.shoulder) for t, arm in arms]))
    smooth(scene.current, "r")


def forearm(scene, arms):
    # Only the velvet sleeve foreshortens. Keep the mitten and fur cuff full size.
    scene.layer("Orbit elbow", "GREG upper sleeve", pivot=(0, 0), at=(LENGTH, 0),
                turn=[(t, arm.elbow) for t, arm in arms])
    smooth(scene.current, "r")
    sleeve(scene.layer("GREG forearm", "Orbit elbow", pivot=(0, 0),
                       scale=[(t, (arm.length*100/LENGTH, 100)) for t, arm in arms]))
    smooth(scene.current, "s")
    p = scene.layer("Mitten", "Orbit elbow", pivot=(0, 0),
                    at=[(t, (arm.length, 0)) for t, arm in arms],
                    turn=[(t, arm.wrist) for t, arm in arms])
    smooth(scene.current, "p", "r")
    p("edge", "74162D", "-13 11 C-22 0 -38 -3 -41 -16 C-43 -26 -36 -36 -24 -36 C-9 -36 3 -23 11 -12 L17 0")
    p("mitten", sun((-24, -25), (-7, 0), "FF6350", "F32234", "A6112C"),
      "-10 9 C-18 0 -35 -5 -38 -16 C-40 -27 -32 -33 -24 -33 C-8 -33 1 -20 9 -11 L15 0")
    p("thumb rim", "7F0E29", "-10 -18 C-23 -30 -36 -26 -37 -17 C-38 -7 -24 -4 -15 -4")
    p("thumb", line((-22, -24), (-22, -5), "FF6551", "F53036", "AF1028"),
      "-10 -15 C-22 -28 -34 -22 -34 -16 C-34 -10 -23 -6 -13 -6")
    p("highlight", "FFAB81", "-32 -16 C-30 -23 -23 -21 -19 -19 C-26 -20 -28 -17 -32 -16")
    p("trim", "455C78", "-24 8 C-22 -5 -8 -19 6 -23 C11 -25 24 -14 24 -8 C24 -1 1 22 -6 23 C-12 24 -24 15 -24 8")
    p("fur", line((-11, -7), (4, 12), "99B2C4", "FFFFFF", "D1E6F2", "9FB6D0"),
      "-21 8 C-18 -4 -5 -17 6 -20 C11 -21 21 -11 21 -8 C21 -4 0 18 -6 20 C-11 20 -21 12 -21 8")
    p("snow", "FFFFFF", "-17 8 C-12 -4 1 -16 7 -16 L10 -13 C1 -9 -12 4 -14 12")


def sleeve(p):
    p("rim", "681329", "-3 -22 C20 -26 49 -23 71 -21 C100 -19 100 21 69 22 C46 24 21 26 -3 22 C-31 19 -31 -19 -3 -22")
    p("velvet", line((20, -22), (24, 21), "FF6552", "FA302D", "D6132A", "960C26"),
      "-3 -19 C23 -22 47 -20 70 -18 C95 -17 94 18 69 19 C47 21 18 22 -3 19 C-27 17 -27 -16 -3 -19")
    p("crease", "A7112C", "9 -3 C24 8 35 1 48 6 C31 6 29 11 36 15 C21 13 15 9 9 -3")
    p("gloss", "FF9D7F", "-13 -6 C-9 -22 13 -18 34 -17 C11 -14 0 -16 -13 -6")
