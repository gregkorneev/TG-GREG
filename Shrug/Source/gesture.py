"""Independent shrug arcs. Each arm has a mirrored local frame with X pointing out."""
from rig import line, sun
from tailoring import button
from hands import hand

# Time, elbow x/y from centre, forearm direction, rotation of palm in body space.
# At rest the wrists dip while the elbows draw in. The second arm arrives later.
MARKS = {
    "L": [
        (0, 154, 644, -58, -5), (18, 158, 639, -59, -7), (34, 154, 646, -57, -3),
        (67, 113, 665, 4, 79), (83, 115, 661, 1, 76), (101, 112, 665, 5, 82),
        (126, 160, 638, -59, -8), (144, 150, 649, -57, -2),
        (162, 156, 639, -60, -7), (180, 154, 644, -58, -5),
    ],
    "R": [
        (0, 158, 652, -58, -2), (22, 160, 645, -58, -6), (40, 155, 651, -57, -2),
        (72, 116, 664, 3, 78), (86, 118, 661, 1, 75), (106, 115, 665, 6, 81),
        (131, 165, 648, -59, -7), (148, 153, 654, -57, 2),
        (167, 160, 648, -58, -4), (180, 158, 652, -58, -2),
    ],
}


def projected_length(angle):
    """The lowered forearm turns toward the viewer."""
    return round(118 - .58 * max(0, angle + 55), 2)


def shoulders(scene):
    a, b, c, d, e, f, g = scene.style["wool"]
    for side, marks in MARKS.items():
        scene.layer("Orbit arm " + side, "Jacket", (0, 0), at=(610, 0),
                    scale=(-100 if side == "L" else 100, 100))
        scene.layer("Orbit elbow " + side, "Orbit arm " + side, (0, 0),
                    at=[(t, (x, y)) for t, x, y, _, _ in marks])
        p = scene.layer("Shoulder " + side, "Orbit elbow " + side, (0, 0),
                        turn=[(t, round(1+(156-x)*.37, 2)) for t, x, _, _, _ in marks],
                        scale=[(t, (100, round(100-(156-x)*.36, 2))) for t, x, _, _, _ in marks])
        p("armhole", a, "-80 -121 C-72 -166 -28 -161 -10 -136 C20 -100 35 -43 38 -5 "
          "C44 51 -32 53 -42 5 C-50 -39 -95 -84 -80 -121")
        p("broadcloth", line((-71, -53), (23, -91), b, c, e, d, c, a),
          "-75 -115 C-70 -156 -36 -156 -15 -132 C11 -97 28 -43 32 -4 "
          "C35 34 -25 44 -35 1 C-48 -49 -84 -77 -75 -115")
        p("piping", line((-69, -111), (7, -86), e, g, e),
          "-74 -124 C-61 -164 -21 -157 -4 -112 C-28 -144 -50 -151 -74 -124")
        p("seam", e, "-72 -120 C-78 -86 -49 -63 -45 -27 C-54 -54 -87 -100 -72 -120")
        p("tension", b, "-58 -73 C-41 -54 -16 -59 1 -68 C-12 -55 -21 -51 -16 -45 "
          "C-33 -51 -42 -46 -47 -43")
        p("fold", a, "-43 -43 C-29 -40 -5 -52 2 -55 C-4 -42 -25 -32 -37 -7")
        p("fold light", f, "-40 -51 C-23 -50 -13 -54 -4 -59 C-14 -49 -31 -44 -40 -51", alpha=48)


def forearms(scene):
    a, b, c, d, e, f, _ = scene.style["wool"]
    for side, marks in MARKS.items():
        axis = "Orbit forearm " + side
        wrist = [(t, (projected_length(angle), 0)) for t, _, _, angle, _ in marks]
        scene.layer(axis, "Orbit elbow " + side, (0, 0),
                    turn=[(t, angle) for t, _, _, angle, _ in marks])
        p = scene.layer("Forearm " + side, axis, (0, 0),
                        scale=[(t, (x*100/118, 100)) for t, (x, _) in wrist])
        p("outline", a, "109 -34 C80 -37 23 -45 -8 -40 C-48 -32 -49 24 -14 37 "
          "C13 47 80 39 109 34 C116 14 116 -16 109 -34")
        p("navy weave", line((60, -39), (60, 39), b, c, e, d, c, b),
          "104 -28 C73 -32 21 -39 -6 -34 C-41 -27 -41 21 -12 31 "
          "C13 39 83 33 104 28 C110 13 110 -12 104 -28")
        p("silk light", sun((77, -17), (14, -18), f, e, d),
          "102 -22 C69 -30 28 -31 4 -23 C31 -23 52 -12 101 -11", alpha=79)
        p("soft fold", b, "-22 21 C1 12 8 -5 34 -7 C14 -7 2 -7 -3 -17 C0 0 -16 11 -22 21")
        p("fold light", e, "-17 24 C-5 19 5 9 9 4 C8 15 -3 22 -17 24")
        p("hem", b, "97 28 C103 14 104 -13 98 -29 105 -28 C111 -13 110 13 104 28")
        p("welt", e, "94 28 C99 12 99 -12 94 -29 C103 -20 103 13 96 28")
        for x in (62, 76, 90):
            button(p, x, 19, 5.4, a, a, c, f, d)
        hand(scene, side, wrist, marks)
        p = scene.layer("Cuff " + side, axis, (0, 0), at=wrist)
        p("outline", a, "-12 -32 C-6 -14 -6 10 -12 32 3 31 C11 14 11 -14 3 -31")
        p("linen", line((0, -28), (0, 29), "8291A6", "FAFFFF", "DFE8F2", "9DACBC"),
          "-8 -28 C-4 -13 -4 14 -9 29 1 27 C7 12 7 -13 1 -27")
        p("rim", "8295AB", "-1 -26 C5 -10 4 13 0 26 2 26 C8 10 8 -14 2 -26")
