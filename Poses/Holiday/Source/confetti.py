"""Foil cutouts: quick launch, independent sideways drift and flutter on the way down."""
from math import cos, radians, sin

from rig import line, mapped

ORIGIN = (526, 614)
LAUNCH = 86
FOIL = (
    ("C16509", "FFC314", "FFFA96"),
    ("087D87", "12CEBD", "8FFFF9"),
    ("AB1939", "FF3653", "FFABA2"),
    ("771787", "E34EEB", "FFB2FF"),
    ("255BCD", "4BA2FF", "ACF7FF"),
    ("097142", "6FDF3A", "DFFF87"),
)
# x at landing, height at apex, y at landing, start delay, ascent, descent, foil, cut.
# The far fan passes behind the portrait. The near fan is angled left of the eyes.
FAR = (
    (1060, 237, 639, 0, 23, 42, 0, "star"),
    (970, 112, 460, 1, 24, 38, 1, "curl"),
    (1053, 425, 850, 3, 19, 35, 3, "strip"),
    (937, 355, 798, 0, 21, 51, 2, "star"),
    (1001, 510, 901, 1, 17, 44, 1, "strip"),
    (908, 197, 652, 3, 23, 47, 0, "curl"),
    (1083, 359, 726, 2, 24, 45, 4, "strip"),
    (873, 79, 463, 0, 29, 39, 3, "strip"),
    (1030, 298, 820, 0, 28, 50, 5, "strip"),
)
NEAR = (
    (115, 271, 797, 0, 21, 38, 2, "curl"),
    (89, 521, 858, 0, 16, 46, 0, "star"),
    (182, 103, 556, 1, 25, 48, 0, "star"),
    (199, 428, 933, 2, 22, 37, 1, "curl"),
    (119, 175, 571, 2, 23, 46, 1, "strip"),
    (96, 388, 890, 4, 26, 39, 3, "strip"),
    (329, 95, 815, 0, 26, 50, 2, "strip"),
    (246, 232, 930, 0, 22, 44, 4, "strip"),
    (155, 500, 785, 3, 14, 37, 5, "strip"),
    (327, 355, 739, 2, 21, 41, 0, "star"),
    (278, 151, 634, 4, 24, 46, 5, "strip"),
    (309, 534, 874, 1, 15, 39, 3, "strip"),
    (386, 223, 934, 1, 19, 47, 1, "strip"),
    (444, 135, 521, 3, 24, 37, 0, "strip"),
    (223, 339, 883, 4, 23, 51, 2, "strip"),
    (144, 599, 926, 1, 9, 37, 4, "strip"),
    (451, 265, 781, 2, 21, 46, 3, "strip"),
    (357, 445, 829, 0, 14, 52, 2, "strip"),
)
CUTS = {
    "star": "0 -21 6 -7 21 -5 10 6 13 20 0 13 -13 20 -10 6 -21 -5 -6 -7",
    "strip": "-7 -14 C-5 -17 5 -17 9 -14 C4 -5 5 5 8 13 L-6 16 C-10 8 -11 -6 -7 -14",
    "curl": "-20 -36 C-30 -3 31 -15 12 19 L9 26 0 22 C20 -5 -37 8 -30 -28",
}


def ease_flight(s, frame, outgoing, incoming):
    # A short acceleration at the mouth, a broad apex and a soft landing.
    key = next(k for k in s.current["ks"]["p"]["k"] if k["t"] == frame)
    key["o"]["x"], key["i"]["x"] = outgoing, incoming


def fan(s, plane, pieces):
    x, y = ORIGIN
    for i, (landing, top, bottom, delay, rise, fall, color, cut) in enumerate(pieces):
        start = LAUNCH + delay
        apex = start + rise
        end = apex + fall
        name = f"{plane} {i+1:02d}"
        wind = "Orbit " + name
        zero = (0, 0)
        s.layer(wind, pivot=ORIGIN, at=[(0, zero), (start, zero), (end, (landing-x, 0)), (180, zero)])
        ease_flight(s, start, .028, .122 + (i % 4)*.06)
        spin = (360 + i*41 % 240) * (-1 if i % 2 else 1)
        size = 92 + i*19 % 23
        flutter = [(f, (22 if j % 2 else size, size)) for j, f in enumerate(range(start+4, end-4, 8+i%5))]
        p = s.layer("Confetti " + name, wind, ORIGIN,
                    at=[(0, zero), (start, zero), (apex, (0, top-y)), (end, (0, bottom-y)), (180, zero)],
                    opacity=[(0, 0), (start, 0), (start+2, 100), (end-12, 100), (end, 0)],
                    scale=[(0, (20, 20)), (start, (20, 20)), *flutter, (end, (20, 20))],
                    turn=[(0, 0), (start, 0), (end, spin), (180, 0)])
        ease_flight(s, start, .06, .55)
        ease_flight(s, apex, .44, .92)
        low, mid, high = FOIL[color]
        p(cut, line((x-13, y-8), (x+12, y+7), low, mid, high, mid, low),
          mapped(CUTS[cut], lambda u, v: (x+u, y+v)))


def burst(s):
    x, y = ORIGIN
    p = s.layer("Golden flash", pivot=ORIGIN,
                scale=[(0, (12, 12)), (86, (12, 12)), (93, (113, 108)), (100, (12, 12))],
                opacity=[(0, 0), (85, 0), (88, 100), (91, 100), (96, 0)])
    for theta, length in ((169, 102), (188, 157), (209, 198), (233, 188), (256, 122)):
        a = radians(theta)
        def ray(u, v):
            return x + u*cos(a) - v*sin(a), y + u*sin(a) + v*cos(a)
        p("spark", line(ray(10, 0), ray(length, 0), "FFFDEA", "FFF592", "FF9E0F"),
          mapped([(0, 0), (length*.48, -10), (length, 0), (length*.39, 11)], ray))
    p("flash", "FFFDD8", "528 615 447 594 471 584 414 540 488 564 488 535")


def glints(s):
    for i, (x, y, start) in enumerate(((208, 320, 101), (376, 450, 93), (232, 610, 116),
                                      (876, 355, 113), (934, 580, 126), (349, 731, 135))):
        p = s.layer(f"Glint {i+1}", pivot=(x, y),
                    opacity=[(0, 0), (start, 0), (start+4, 100), (start+10, 100), (start+17, 0)],
                    scale=[(0, (12, 12)), (start, (12, 12)), (start+7, (115, 115)), (start+17, (12, 12))])
        p("shine", line((x, y-26), (x, y+28), "FFC315", "FFF8AC", "FFB326"),
          mapped("0 -33 C4 -6 7 -4 24 0 C6 3 3 9 0 33 C-4 7 -7 3 -23 0 C-6 -4 -3 -8 0 -33",
                 lambda u, v: (x+u, y+v)))
