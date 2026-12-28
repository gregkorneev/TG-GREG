"""One scarlet shape throughout: pressed pocket square, unfolding silk and a buoyant heart."""
from rig import bez, keys, line, mapped, oval, sun
from motion import pinch, sample, smooth

# The silhouettes share the same nine landmarks, starting at the central notch.
# In the middle drawing the loose corners have lifted, but the silk is still pleated.
HEART = """0 -64
C-14 -86 -33 -99 -57 -99 C-93 -99 -119 -71 -119 -36
C-119 3 -94 31 -71 52 C-47 74 -17 98 -5 105
C-2 107 2 107 5 105 C19 96 48 74 71 52
C96 29 119 1 119 -36 C119 -71 93 -99 57 -99
C32 -99 13 -85 0 -64"""
CLOTH = """-10 -57
C-26 -68 -46 -85 -63 -85 C-69 -75 -95 -49 -119 -35
C-93 -19 -85 3 -69 18 C-49 45 -24 58 -2 84
C4 78 7 71 13 69 C31 60 59 49 79 50
C85 23 107 -3 114 -16 C95 -38 80 -70 74 -85
C42 -83 12 -65 -10 -57"""
FOLDED = """-4 -28
C-17 -30 -39 -33 -54 -35 C-75 -19 -94 16 -114 36
C-103 41 -94 42 -73 42 C-51 42 -26 42 -5 42
C-1 42 6 42 11 42 C39 42 61 42 86 42
C96 26 105 -16 109 -57 C101 -56 92 -53 84 -51
C51 -41 18 -35 -4 -28"""

# t, horizontal and vertical stretch, rotation. Two asymmetrical beats around the wink.
STRETCH = [
    (0, 98, 98, -8), (7, 105, 107, -5), (16, 97, 94, -4),
    (24, 102, 104, -8), (34, 96, 95, -10), (43, 94, 90, -7),
    (51, 71, 63, -1), (58, 48, 44, 13), (65, 36, 29, -11),
    (72, 29, 23, 7), (79, 17, 14, -3), (112, 17, 14, -3),
    (116, 18, 15, -3), (122, 30, 28, -12), (128, 39, 35, 11),
    (134, 50, 48, -15), (141, 76, 83, -12), (150, 102, 105, -4),
    (160, 95, 92, -6), (172, 98, 98, -9), (180, 98, 98, -8),
]
# The silk follows the pinch point on the way in and out. Only a released
# heart has its own flight arc. Both tips of the cloth disappear into the welt.
FLIGHT = [
    (0, 245, 400), (8, 241, 391), (16, 245, 399), (25, 249, 384),
    (36, 243, 405), (43, 241, 434), (52, 272, 509), (59, 352, 536),
    (63, *pinch(63)), (75, *pinch(75)), (80, 665, 613), (115, 665, 613),
    (119, *pinch(119)), (130, *pinch(130)), (135, 339, 534), (140, 285, 488),
    (148, 246, 384), (154, 238, 369), (165, 243, 407), (180, 245, 400),
]
TRANSFORM = [(0, HEART), (48, HEART), (61, CLOTH), (69, CLOTH), (79, FOLDED),
             (115, FOLDED), (124, CLOTH), (132, CLOTH), (147, HEART), (180, HEART)]
GLOSS = [(0, 100), (48, 100), (56, 0), (137, 0), (146, 100), (180, 100)]
PLEAT = [(0, 0), (50, 0), (62, 100), (70, 100), (79, 0),
         (116, 0), (124, 100), (132, 100), (145, 0), (180, 0)]


def position(t):
    if 63 <= t <= 75 or 119 <= t <= 130:
        return pinch(t)
    return sample(FLIGHT, t)


def silk(s, move):
    z, u, v = s.style["linen"]
    frames = sorted(set(move.times + [r[0] for r in STRETCH + FLIGHT]))
    stretch = [(t, sample(STRETCH, t)) for t in frames]
    p = s.layer("Silk heart", "Jacket", (0, 0),
                at=[(t, position(t)) for t in frames],
                scale=[(t, (x, y)) for t, (x, y, _) in stretch],
                turn=[(t, round(r, 2)) for t, (_, _, r) in stretch])
    smooth(s.current, "p", "s", "r")

    def shell(name, ink, sx=1, sy=1, shift=0):
        def outline(d):
            return bez(mapped(d, lambda x, y: (sx*x, sy*y + (shift if d == HEART else 0))))
        p(name, ink, HEART)
        s.current["shapes"][0]["it"][0]["ks"] = keys(TRANSFORM, outline)

    shell("silhouette", line((-19, -100), (17, 99), "BB1025", z, "740925", "650722"))
    shell("ruby bevel", line((-58, -92), (25, 91), v, "FF263B", "D1092C", "A3032B"), .951, .942, -1)
    shell("silk", sun((-35, -52), (54, 73), "FF7364", "FF3D42", u, "CB0328", "920626"), .922, .89, -5)

    def fold(name, ink, path):
        # Draw the fold back under the top seam as the two pleats close.
        tucked = mapped(path, lambda x, y: (x*.72, y*.31+13))
        p(name, ink, path, tucked, alpha=PLEAT,
          track=[(0, 0), (69, 0), (79, 1), (115, 1), (124, 0), (180, 0)])

    fold("left fold", line((-74, -75), (0, 41), "FFAA91", "F73540", "B00526"),
      "-58 -67 C-39 -43 -29 -12 -1 24 L-69 -26 -93 -33")
    fold("right fold", line((-30, -23), (64, 28), "A50325", "EF1733", "FF7872"),
      "-57 9 C-39 -26 18 -51 65 -72 C54 -44 24 -40 11 16 L6 49")
    fold("satin", "FFD4AD", "-13 -38 C6 -49 51 -68 65 -73 L54 -65 9 -41")
    p("silk ridge", v, "-55 -28 -4 -23 -46 -14 -75 -10",
      alpha=[(0, 0), (70, 0), (79, 94), (115, 94), (124, 0), (180, 0)])
    highlights(s)


def highlights(s):
    # A broad travelling reflection, two tight catchlights and a warm bounce
    # on the bottom rim read at different scales. No masks, blur or effects.
    p = s.layer("Heart reflections", "Silk heart", (0, 0), opacity=GLOSS,
                scale=[(0, (100, 100)), (48, (100, 100)), (56, (78, 75)),
                       (135, (78, 75)), (147, (100, 100)), (180, (100, 100))])
    p("lower return", line((-42, 37), (16, 95), "DA072C", "FA1A37", "FF6753"),
      "-101 -2 C-82 24 -46 50 18 41 C48 37 75 19 98 1 C79 30 36 68 0 94 C-33 70 -86 33 -101 -2", alpha=36)
    p("right dome", sun((54, -62), (78, -13), "FF8479", "FF3F45", "FD2037"),
      "-9 -37 C16 -101 85 -109 103 -58 C111 -24 88 -12 62 -10 C20 -6 0 22 -21 21 C-18 5 -15 -19 -9 -37", alpha=76)
    p("notch", line((0, -62), (-25, -22), "AD0824", "D4102C", "FF393C"),
      "0 -55 C-13 -43 -15 -6 -31 5 C-24 -11 -17 -44 -14 -49 C-10 -58 -12 -64 -18 -72", alpha=43)
    p("left dome", line((-62, -88), (-50, -10), "FFB09A", "FF635C", "FF433F"),
      "-104 -43 C-101 -78 -64 -101 -33 -81 C-9 -66 -27 -52 -44 -49 C-72 -45 -96 -17 -104 -43")
    p("softbox", line((-89, -77), (-83, -39), "FFFFFF", "FFF1D4", "FFAE91"),
      "-95 -53 C-89 -70 -72 -81 -56 -80 C-41 -79 -42 -69 -54 -66 C-72 -62 -79 -44 -90 -44 C-96 -44 -97 -48 -95 -53")
    p("pin light", "FFF4E0", oval(-93, -30, 5, 5.5), oval(-86, -26, 4, 4.5),
      track=[(0, 0), (12, 1), (26, 0), (45, 1), (148, 1), (167, 0), (180, 0)], alpha=92)
    p("window", line((56, -83), (88, -45), "FFDEC5", "FF9383", "FF544F"),
      "27 -69 C54 -96 95 -76 99 -48 C80 -71 56 -71 34 -62 C28 -60 22 -63 27 -69")
    p("right glint", "FFF7DF", oval(63, -70, 9, 4.5), oval(51, -72, 6, 4),
      track=[(0, 0), (13, 1), (29, 0), (45, 1), (147, 1), (166, 0), (180, 0)], alpha=85)
    p("rim", line((91, -6), (26, 75), "FF4143", "FF9777", "FF393B"),
      "101 -22 C99 11 52 58 9 79 C44 53 84 14 101 -22")
    p("underside", "FF5660", "-51 55 C-32 72 -9 87 0 89 L24 75 2 96 C-4 97 -34 73 -51 55")
