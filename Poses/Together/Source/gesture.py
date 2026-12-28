"""Two independent elbows follow one pair of contact points on the star."""
from math import atan2, degrees, hypot

from motion import sample, smooth
from rig import line, sun

# Frame, star height, left/right hand withdrawal, left and right elbow positions.
MARKS = [
    (  0, 177,  0,  0, 181, 301, 344, 302),
    ( 12, 184,  0,  0, 179, 307, 343, 306),
    ( 33, 166,  0,  0, 185, 288, 348, 290),
    ( 54, 219,  0,  0, 185, 331, 341, 332),
    ( 60, 212,  0,  0, 184, 326, 339, 328),
    ( 66, 215,  0,  0, 184, 328, 340, 329),
    ( 82, 215, 22, 30, 176, 339, 347, 344),
    (102, 215, 33, 35, 184, 339, 375, 358),
    (123, 215, 31, 33, 182, 337, 376, 356),
    (142, 215, 20, 16, 176, 340, 347, 342),
    (156, 215,  0,  0, 184, 328, 340, 329),
    (163, 219,  0,  0, 185, 331, 341, 332),
    (180, 177,  0,  0, 181, 301, 344, 302),
]
TIMES = sorted(set(range(0, 181, 3)) | {row[0] for row in MARKS})
POSES = [(t, sample(MARKS, t)) for t in TIMES]


def track(fn):
    return [(t, fn(*pose)) for t, pose in POSES]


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


def sleeve(p):
    p("rim", "681329", "-3 -22 C20 -26 49 -23 71 -21 C100 -19 100 21 69 22 C46 24 21 26 -3 22 C-31 19 -31 -19 -3 -22")
    p("velvet", line((20, -22), (24, 21), "FF6552", "FA302D", "D6132A", "960C26"),
      "-3 -19 C23 -22 47 -20 70 -18 C95 -17 94 18 69 19 C47 21 18 22 -3 19 C-27 17 -27 -16 -3 -19")
    p("crease", "A7112C", "9 -3 C24 8 35 1 48 6 C31 6 29 11 36 15 C21 13 15 9 9 -3")
    p("gloss", "FF9D7F", "-13 -6 C-9 -22 13 -18 34 -17 C11 -14 0 -16 -13 -6")


def arm(p):
    p("contour", "92320B", "-1 -13 C18 -14 56 -11 71 -9 C82 -8 82 9 71 9 C47 10 25 17 -3 14 C-20 11 -18 -12 -1 -13")
    p("skin", line((35, -11), (35, 13), "FFD295", "FFA562", "F3843C"),
      "0 -11 C17 -12 57 -9 71 -7 C79 -6 79 7 71 7 C46 8 25 14 -2 12 C-17 10 -15 -10 0 -11")
    p("glow", "FFD397", "-9 -4 C-6 -14 19 -9 38 -8 C16 -7 0 -8 -9 -4")


def elbows(scene):
    segment(scene, "GREG upper sleeve", track(lambda y, l, r, a, b, x, z: ((373, 290), (x, z))), sleeve)
    segment(scene, "Ksenia upper arm", track(lambda y, l, r, x, z, *_: ((174, 277), (x, z))), arm)


def hands(scene):
    left = track(lambda y, l, r, a, b, x, z: ((a, b), (212-l, y+42+l*.5)))
    right = track(lambda y, l, r, a, b, x, z: ((x, z), (307+r, y+42+r*.5)))
    segment(scene, "GREG forearm", right, sleeve)
    segment(scene, "Ksenia forearm", left, arm)
    p = scene.layer("Mitten", pivot=(0, 0), at=[(t, end) for t, (_, end) in right],
                    turn=track(lambda y, l, r, *_: -r*.58 or 0))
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
