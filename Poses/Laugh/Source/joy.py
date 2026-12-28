"""Two laughing fits separated by a breath. Work in the upright portrait plane."""
from reader import frontal
from portrait import face
from rig import UNIT, front, keys, line, mapped, oval, pt, sun

# Frame, head displacement, tilt relative to upright, vertical stretch, jaw opening.
BEATS = [
    (0, -12, -16, -9, 101, 100),
    (13, -5, 14, -5, 97, 71),
    (27, 4, -13, 2, 101, 97),
    (40, 7, 13, 4, 98, 62),
    (54, 13, -10, 8, 101, 94),
    (67, 10, 10, 6, 99, 72),
    (76, 6, 1, 4, 100, 80),
    (91, -2, 12, -2, 99, 40),
    (106, -6, 3, -4, 100, 27),
    (119, -4, -2, -3, 100, 34),
    (131, 3, 14, 1, 98, 56),
    (145, 9, -16, 6, 101, 99),
    (160, -1, 15, -2, 97, 64),
    (170, -8, -3, -7, 100, 87),
    (180, -12, -16, -9, 101, 100),
]
SQUINT = [(0, 100), (90, 100), (92, 0), (122, 0), (124, 100), (180, 100)]


def eyes(s, layers, side):
    left = side == "L"
    sign = -1 if left else 1
    x = 610 + sign*90
    orbit = layers["Orbit " + side]["ks"]
    orbit["p"] = keys([(t, [*pt(*front(x, 411 + (100-jaw)*.20)), 0])
                       for t, *_, jaw in BEATS])
    iris = layers["Eye " + side]["ks"]
    iris["s"] = keys([(t, [100, h, 100]) for t, h in
                      [(0, .2), (90, .2), (99, 94), (108, 100), (115, 94), (124, .2), (180, .2)]])
    iris["o"] = keys([(0, 0), (90, 0), (91, 100), (123, 100), (124, 0), (180, 0)])
    brow = layers["Brow " + side]["ks"]
    bx, by, _ = brow["a"]["k"]
    brow["p"] = keys([(t, [bx, round(by+UNIT*(-2-.09*jaw), 2), 0])
                      for t, *_, jaw in BEATS])
    brow["r"] = keys([(t, round(sign*(jaw*.022+9), 2)) for t, *_, jaw in BEATS])
    # Rounded squeezed eyelids. The inner corners rise as the cheeks lift.
    arc = [(0, 108, 411), (14, 86, 417), (28, 106, 411), (41, 84, 418),
           (55, 107, 411), (69, 91, 416), (78, 96, 414), (90, 20, 421),
           (124, 20, 421), (131, 86, 417), (146, 108, 411), (161, 83, 418),
           (180, 108, 411)]
    p = s.layer("Laugh lid " + side, "Orbit joy", (0, 0),
                at=[(t, (x, y)) for t, _, y in arc],
                scale=[(t, (78+.22*h, h)) for t, h, _ in arc],
                opacity=SQUINT, turn=sign*7)
    p("crease", "EE9252", "-39 13 C-19 -17 14 -17 41 12 C15 -2 -12 -3 -39 13")
    p("arc", line((0, -24), (0, 15), "2F140E", "120C10", "522111"),
      "-43 4 C-24 -32 20 -34 43 3 C49 14 40 19 32 12 C13 -5 -12 -5 -32 13 "
      "C-42 20 -49 14 -43 4")
    p("soft edge", "623123", "-31 -6 C-17 -24 12 -29 28 -10 C12 -22 -10 -22 -31 -6")


def smile(s):
    # All mouth contours bend into the same grin. The enamel and tongue
    # disappear as the lips meet, without cross-fading two different mouths.
    bend = [(0, 0), (90, 0), (101, 1), (113, 1), (124, 0), (180, 0)]
    inside = [(0, 100), (93, 100), (100, 0), (114, 0), (121, 100), (180, 100)]
    paint = s.layer("Smile", "Orbit joy", (0, 0),
                    at=[(t, (610, 484-.43*jaw)) for t, *_, jaw in BEATS],
                    scale=[(t, (53+jaw*.47, jaw)) for t, *_, jaw in BEATS])

    def p(name, color, path):
        # Take the upper edge of a parabola as the centreline of the smile.
        closed = mapped(path, lambda x, y: (x, (1-(x/70)**2)*49 + .13*y))
        paint(name, color, path, closed, alpha=inside, track=bend)

    paint("lower lip", "FFE0B6", "-54 41 C-38 86 35 87 53 40 C28 68 -24 69 -54 41",
          "-54 5 C-38 107 35 108 53 5 C28 83 -24 83 -54 5", track=bend)
    paint("lip edge", line((0, -1), (0, 72), "853319", "AF421E", "B75422"),
          "-72 7 C-75 -2 -70 -6 -60 -4 C-27 3 29 4 60 -4 C71 -7 75 -1 71 10 "
          "C56 51 30 69 0 69 C-34 69 -59 47 -72 7",
          "-72 4 C-77 -14 -70 -32 -60 -15 C-29 47 29 47 60 -15 C70 -32 77 -14 72 4 "
          "C55 49 26 69 0 69 C-26 69 -55 49 -72 4", track=bend)
    p("open mouth", sun((0, 59), (0, -1), "BF3C46", "641B29", "360E19"),
      "-65 4 C-26 13 25 14 65 4 C56 40 25 64 0 63 C-33 62 -54 37 -65 4")
    p("tongue", line((0, 37), (0, 62), "FF6570", "F34051", "D32943"),
      "-40 45 C-23 34 -8 34 0 40 C9 35 25 34 39 45 C17 68 -18 69 -40 45")
    p("tongue light", "FF9B96", "-31 45 C-24 39 -10 38 -6 42 C-12 42 -21 46 -31 45")
    p("enamel", line((-60, 2), (60, 4), "E3C2B3", "FFFCF3", "FFFFFF", "FFFDF7", "E4BFAA"),
      "-65 3 C-35 11 35 11 65 3 C62 10 58 17 53 21 C23 29 -22 29 -53 21 C-58 16 -62 10 -65 3")
    p("glaze", "FFFFFF", "-50 8 C-25 12 23 12 50 8 C27 17 -28 17 -50 8")


def portrait(s):
    start = len(s.parts)
    face(s)
    layers = {layer["nm"]: layer for layer in s.parts[start:]}
    # Replace the one-eye wink and the thin smile, keeping the original eyes.
    for name in ("Smile", "Lid L"):
        s.parts.remove(layers.pop(name))
        del s.ids[name]
    frontal(s.parts[start:])
    head = layers["Head"]
    del head["parent"]
    head["ks"].update(
        p=keys([(t, [*pt(610+x, 345+y), 0]) for t, x, y, *_ in BEATS]),
        r=keys([(t, 7.5+r) for t, _, _, r, *_ in BEATS]),
        s=keys([(t, [100, h, 100]) for t, _, _, _, h, _ in BEATS]))
    layers["Chestnut quiff"]["ks"]["r"] = keys([
        (0, -.8), (15, 1), (30, -.4), (43, .65), (58, -.8), (76, .4),
        (105, 0), (133, .8), (147, -.7), (162, 1.1), (180, -.8)])
    layers["Nose"]["ks"]["p"] = keys([(t, [*pt(*front(610, 467-.50*jaw)), 0])
                                      for t, *_, jaw in BEATS])
    s.layer("Orbit joy", "Head", (610, 345), turn=-7.5)
    # Lift the cheek pads into the lower lids as the jaw opens.
    p = s.layer("Cheeks", "Orbit joy", (610, 460),
                at=[(t, (0, round(9-.20*jaw, 2))) for t, *_, jaw in BEATS],
                scale=[(t, (100, 72+.28*jaw)) for t, *_, jaw in BEATS],
                opacity=[(t, 12+.82*jaw) for t, *_, jaw in BEATS])
    for x in (493, 727):
        p("flush", sun((x, 460), (x+46, 460), "FF815E", "FF9B76", "FFC18D"),
          oval(x, 460, 46, 21), alpha=68)
        p("gleam", "FFE8C0", oval(x-12, 455, 7, 2.5), alpha=67)
    blush = s.current
    for side in ("L", "R"):
        eyes(s, layers, side)
    smile(s)
    # Paint the blush under the eyes and restore sequential IDs after replacing the wink.
    s.parts.remove(blush)
    s.parts.insert(s.parts.index(layers["Orbit L"]), blush)
    for i, layer in enumerate(s.parts, 1):
        layer["ind"] = s.ids[layer["nm"]] = i
