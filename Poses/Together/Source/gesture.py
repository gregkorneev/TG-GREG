"""Shared star trajectory and Ksenia's arm."""
from math import atan2, degrees, hypot

from motion import sample, smooth
from rig import line

# Frame, star height, Ksenia's hand withdrawal and elbow position.
MARKS = [
    (  0, 177,  0, 181, 301),
    ( 12, 184,  0, 179, 307),
    ( 33, 166,  0, 185, 288),
    ( 54, 219,  0, 185, 331),
    ( 60, 212,  0, 184, 326),
    ( 66, 215,  0, 184, 328),
    ( 82, 215, 22, 176, 339),
    (102, 215, 33, 184, 339),
    (123, 215, 31, 182, 337),
    (142, 215, 20, 176, 340),
    (156, 215,  0, 184, 328),
    (163, 219,  0, 185, 331),
    (180, 177,  0, 181, 301),
]
TIMES = sorted(set(range(0, 181, 3)) | {row[0] for row in MARKS})
POSES = [(t, sample(MARKS, t)) for t in TIMES]


def track(fn):
    return [(t, fn(*pose)) for t, pose in POSES]


def star_heights():
    # Extra samples for the turn of the forearm while the star is stationary.
    times = sorted(set(TIMES) | set(range(66, 156, 2)))
    return [(t, sample(MARKS, t)[0]) for t in times]


def place_star(scene, layers):
    pivot = tuple(layers["Gold star"]["ks"]["a"]["k"][:2])
    p = scene.layer("Star socket", "Gold star", pivot=(0, 0), at=pivot)
    p("brass rim", "99400C", "-6 10 6 10 8 24 C3 26 -3 26 -8 24")
    p("brass", line((-6, 20), (6, 20), "F69B08", "FFFF86", "DF7310"),
      "-4 12 4 12 6 23 C2 24 -2 24 -6 23")
    scene.layer("Gold star", pivot=pivot, scale=(114, 114),
                at=track(lambda y, *_: (260-pivot[0], y-pivot[1])))
    smooth(scene.current, "p")
    scene.current["shapes"] = layers["Gold star"]["shapes"]
    scene.layer("Starshine", "Gold star", pivot=pivot,
                scale=[(0, (8, 8)), (55, (8, 8)), (68, (142, 142)), (91, (8, 8))],
                opacity=[(0, 0), (55, 0), (64, 100), (74, 100), (91, 0)])
    scene.current["shapes"] = layers["Starshine"]["shapes"]


def segment(scene, name, joints, paint):
    # Draw the limb on a 70-pixel horizontal axis. Independent rotations and
    # projected lengths maintain contact between shoulder, elbow and wrist.
    def angle(a, b):
        return round(degrees(atan2(b[1]-a[1], b[0]-a[0])), 2)

    p = scene.layer(name, pivot=(0, 0), at=[(t, a) for t, (a, b) in joints],
                    turn=[(t, angle(a, b)) for t, (a, b) in joints],
                    scale=[(t, (hypot(b[0]-a[0], b[1]-a[1])*100/70, 100)) for t, (a, b) in joints])
    smooth(scene.current, "p", "r", "s")
    paint(p)


def arm(p):
    p("contour", "92320B", "-1 -13 C18 -14 56 -11 71 -9 C82 -8 82 9 71 9 C47 10 25 17 -3 14 C-20 11 -18 -12 -1 -13")
    p("skin", line((35, -11), (35, 13), "FFD295", "FFA562", "F3843C"),
      "0 -11 C17 -12 57 -9 71 -7 C79 -6 79 7 71 7 C46 8 25 14 -2 12 C-17 10 -15 -10 0 -11")
    p("glow", "FFD397", "-9 -4 C-6 -14 19 -9 38 -8 C16 -7 0 -8 -9 -4")


def upper_arm(scene):
    segment(scene, "Ksenia upper arm", track(lambda y, l, x, z: ((174, 277), (x, z))), arm)


def forearm(scene):
    left = track(lambda y, l, a, b: ((a, b), (212-l, y+42+l*.5)))
    segment(scene, "Ksenia forearm", left, arm)
    p = scene.layer("Palm", pivot=(0, 0), at=[(t, end) for t, (_, end) in left],
                    turn=track(lambda y, l, *_: l*.36))
    smooth(scene.current, "p", "r")
    p("edge", "92320B", "-9 0 C-9 -7 -12 -20 -9 -28 C-6 -34 0 -32 0 -23 L1 -18 C6 -21 8 -28 14 -32 C19 -35 22 -31 20 -27 C25 -29 29 -25 26 -20 C32 -22 35 -16 30 -12 L23 -5 C22 1 13 5 6 6 L3 9")
    p("skin", line((-6, -25), (13, 6), "FFCE96", "FFAA69", "EF7A32"),
      "-7 2 C-6 -9 -10 -18 -7 -27 C-5 -31 -2 -29 -2 -23 L0 -14 C8 -18 10 -27 15 -30 C19 -33 20 -29 17 -26 C21 -26 27 -26 24 -20 C29 -21 33 -17 28 -13 L21 -6 C20 0 13 3 5 4 L3 8")
    p("index", "C2531B", "8 -16 C16 -26 20 -29 24 -26 C18 -26 13 -18 8 -16")
    p("finger", "C2531B", "15 -11 C20 -19 26 -22 29 -19 C24 -20 20 -13 15 -11")
    p("fold", "D76629", "0 -14 C6 -13 8 -9 7 -4 C6 -10 3 -11 0 -14")
    p("shine", "FFE2A9", "9 -21 C14 -31 18 -32 18 -29 C15 -29 12 -23 9 -21")
