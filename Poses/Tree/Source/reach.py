"""One mitten travels between the crown of the fir and the party popper."""
from math import atan2, degrees, hypot

from rig import END, keys, line, pt, sun
from motion import sample, smooth
from popper import hands
from winter import WINE, SHADOW, sleeves

# Frame, elbow, wrist, mitten angle in jacket space. The forearm sweeps
# toward the viewer midway through the reach. The thumb follows the wrist.
MARKS = [
    (0,   365, 593, 280, 495, -124),
    (9,   362, 587, 283, 484, -123),
    (30,  370, 637, 278, 561, -126),
    (38,  375, 641, 282, 559, -125),
    (45,  393, 657, 308, 567, -120),
    (53,  414, 685, 366, 612, -103),
    (60,  430, 711, 438, 638,  -63),
    (68,  449, 719, 502, 662,  -16),
    (75,  459, 713, 525, 690,    0),
    (85,  460, 713, 524, 684,   -5),
    (94,  459, 720, 526, 701,    3),
    (102, 457, 715, 523, 691,    0),
    (111, 433, 722, 469, 655,  -31),
    (123, 404, 719, 376, 656,  -87),
    (131, 403, 716, 370, 660, -100),
    (143, 394, 688, 332, 619, -115),
    (157, 368, 642, 273, 562, -126),
    (163, 369, 644, 274, 563, -125),
    (180, 365, 593, 280, 495, -124),
]
TIMES = sorted(set(range(0, END + 1, 3)) | {row[0] for row in MARKS} |
               set(range(46, 73, 2)) | set(range(103, 124, 2)))
SHOULDER = (516, 550)
CUFF = (521, 678)


def solve(t):
    ex, ey, wx, wy, angle = sample(MARKS, t)
    dx, dy = ex-SHOULDER[0], ey-SHOULDER[1]
    return {
        "upper": round(degrees(atan2(-dx, dy)), 2),
        "length": (100, hypot(dx, dy)*100/160),
        "elbow": (ex, ey),
        "axis": round(degrees(atan2(wy-ey, wx-ex)), 2),
        "reach": (hypot(wx-ex, wy-ey), 100),
        "wrist": [*pt(wx, wy), 0],
        "turn": round(angle, 2),
    }


POSES = [(t, solve(t)) for t in TIMES]


def track(name):
    return [(t, pose[name]) for t, pose in POSES]


def arms(s):
    # Reuse the far sleeve. The near sleeve has its own moving shoulder.
    sleeves(s)
    shapes = s.current["shapes"]
    midline = pt(616, 0)[0]
    shapes[:] = [g for g in shapes if g["it"][0]["ks"]["k"]["v"][0][0] > midline]
    assert len(shapes) == 5 and shapes[-1]["nm"] == "velvet border"
    p = s.layer("Reaching sleeve", "Jacket", SHOULDER, turn=track("upper"), scale=track("length"))
    smooth(s.current, "r", "s")
    p("piped edge", WINE, "470 557 C469 493 552 489 562 550 C574 609 572 661 565 714 "
      "C559 780 465 774 465 712 C464 649 461 614 470 557")
    p("wool", line((464, 600), (568, 609), "BE1426", "FC3537", "FF5045", "D91527", "980D26"),
      "477 555 C481 501 545 499 555 552 C564 595 567 671 558 712 "
      "C551 768 474 767 473 711 C472 652 469 621 477 555")
    p("fold", SHADOW, "546 562 C522 614 546 641 499 672 513 667 500 688 547 694 561 661")
    p("light", "FF9582", "477 658 C471 612 477 544 496 531 C483 578 489 624 477 658")


def reach(s):
    p = s.layer("Turning cuff", "Jacket", (0, 0), at=track("elbow"),
                turn=track("axis"), scale=track("reach"))
    smooth(s.current, "p", "r", "s")
    p("border", WINE, "93 -47 C67 -50 23 -59 -6 -52 C-67 -46 -67 43 -6 52 "
      "C24 58 79 53 96 47 C107 14 105 -27 93 -47")
    p("wool", sun((10, -16), (26, 47), "FF6A51", "F83434", "C01229"),
      "88 -41 C64 -45 23 -51 -5 -45 C-58 -38 -57 36 -6 45 "
      "C26 51 63 46 91 40 C99 11 98 -26 88 -41")
    p("crease", SHADOW, "-9 -20 C4 -2 31 -8 46 -5 C23 -4 26 10 31 17 C13 14 -2 1 -9 -20")
    p("edge light", "FF9681", "-29 -26 C-47 0 -25 39 33 40 C-18 51 -61 5 -29 -26")

    # Keep the original popper, seal and firing hand. Replace the fixed
    # pivot of the near sleeve with an independently orientable glove.
    hands(s)
    glove = s.current
    assert glove["nm"] == "Left forearm"
    sleeve = {"border", "velvet", "fold", "light"}
    glove["shapes"] = [g for g in glove["shapes"] if g["nm"] not in sleeve]
    glove["ks"]["a"]["k"] = [*pt(*CUFF), 0]
    glove["ks"]["p"] = keys(track("wrist"))
    glove["ks"]["r"] = keys(track("turn"))
    smooth(glove, "p", "r")
