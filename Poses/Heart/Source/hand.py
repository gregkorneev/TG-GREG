"""The four fingers curl in sequence. The thumb passes in front of the silk."""
from rig import bez, keys, line, mapped, sun
from motion import smooth
from arm import cuff

EDGE = "9E440D"
SKIN = ("FFE6BC", "FFD398", "FFB66B", "E57A2C")


def paint_grip(s, delay=0):
    # Keep the hand partly closed on the small recovery arc below the pocket.
    phases = [(0, 0), (45+delay, 0), (62+delay, 1), (82, 1), (97, .85),
              (114, 1), (129+delay, 1), (145+delay, 0), (180, 0)]

    def draw(name, ink, extended, pinched, alpha=100):
        s.paint(name, ink, extended, alpha=alpha)
        start, end = bez(extended), bez(pinched)
        assert len(start["v"]) == len(end["v"]), name

        def mix(amount):
            if amount == 0:
                return start
            if amount == 1:
                return end
            shape = {"c": True}
            for key in ("v", "i", "o"):
                shape[key] = [[round(a + (b-a)*amount, 2) for a, b in zip(p, q)]
                              for p, q in zip(start[key], end[key])]
            return shape

        s.current["shapes"][0]["it"][0]["ks"] = keys(phases, mix)
    return draw


def palm(s, move):
    s.layer("Palm", "Orbit elbow", (0, 0), at=move["wrist"], turn=move["hand"], scale=move["size"])
    smooth(s.current, "p", "r", "s")
    p = paint_grip(s)
    p("hand edge", EDGE,
      "-8 -23 C15 -24 23 -41 60 -41 C85 -42 106 -29 123 -18 C136 -6 121 20 107 23 C75 28 44 32 26 27 C11 23 2 23 -9 24",
      "-8 -23 C10 -23 27 -39 50 -38 C68 -37 85 -25 91 -13 C99 1 76 29 60 34 C42 41 24 35 14 29 C6 26 1 23 -9 24")
    p("hand", sun((61, 15), (48, -50), *SKIN),
      "-6 -17 C19 -20 25 -36 60 -35 C89 -36 102 -25 119 -14 C128 -4 117 13 105 17 C78 23 47 28 26 22 C13 18 2 18 -7 19",
      "-6 -17 C18 -19 25 -33 50 -32 C65 -31 80 -21 86 -9 C93 1 72 24 59 28 C46 34 28 31 16 23 C8 20 2 18 -7 19")
    p("wrist crease", "D37023",
      "17 -22 C13 -8 13 7 20 20 C10 14 7 -13 17 -22",
      "15 -23 C12 -8 12 13 19 24 C9 18 6 -14 15 -23", 64)
    fingers(s)
    cuff(s, move)


def fingers(s):
    # Two cubic sides and a rounded tip per finger, from the far edge of the palm forward.
    shapes = [
        ("Index", 0,
         "61 19 C100 18 120 30 135 44 C153 60 168 34 149 16 C128 -3 101 -9 65 -11",
         "32 -6 C52 -17 69 -14 80 -5 C95 7 108 -13 94 -26 C81 -38 47 -43 28 -29"),
        ("Middle", -1,
         "76 8 C113 9 136 16 153 26 C173 39 185 15 160 1 C133 -14 105 -23 72 -21",
         "42 14 C53 14 60 19 74 22 C95 28 102 2 85 -6 C74 -12 55 -17 43 -13"),
        ("Ring", -2,
         "76 -3 C104 -2 130 4 148 11 C171 21 176 -1 151 -11 C128 -23 102 -32 66 -30",
         "35 28 C45 29 55 36 64 37 C79 40 86 20 74 13 C62 5 47 1 39 1"),
        ("Little", -3,
         "57 -18 C93 -14 109 -11 125 -5 C145 4 148 -17 134 -23 C117 -31 89 -41 58 -41",
         "17 30 C23 36 34 44 44 44 C57 47 68 32 54 24 C46 19 32 14 26 11"),
    ]
    for i, (name, delay, opened, closed) in enumerate(shapes):
        s.layer(name + " finger", "Palm", (0, 0))
        p = paint_grip(s, delay)
        p("outline", EDGE, opened, closed)

        def inset(path, x, y):
            return mapped(path, lambda u, v: (x + (u-x)*.90, y + (v-y)*.73))

        center = (26, 12, -1, -19)[i]
        knuckle = (-19, 5, 20, 30)[i]
        p("skin", line((102, min(center, knuckle)-11), (102, max(center, knuckle)+15),
                       "FFB268", "FFE1AA", "FFC17B", "DE7024"),
          inset(opened, 111, center), inset(closed, 50-i*6, knuckle))

    s.layer("Heel of palm", "Palm", (0, 0))
    p = paint_grip(s)
    p("knuckles", sun((76, 8), (38, -47), *SKIN),
      "24 -22 C47 -42 75 -36 104 -26 C86 -17 94 -8 119 -1 C94 -2 92 7 115 14 C87 8 80 18 98 22 C66 20 38 29 24 -22",
      "9 -12 C27 -36 56 -35 69 -27 C57 -25 56 -19 67 -12 C54 -16 47 -4 55 1 C43 -1 38 8 39 14 C28 8 25 15 9 -12")
    p("palm line", "E58A40",
      "35 -19 C64 -27 81 -14 84 1 C76 -10 68 -21 35 -19",
      "18 -14 C30 -24 44 -27 53 -24 C41 -24 31 -20 18 -14")
    p("cast shadow", "BF351D",
      "47 19 C60 12 96 5 118 12 C97 16 66 22 47 19",
      "28 2 C50 -1 63 -4 80 -3 C66 5 43 10 28 2",
      [(0, 26), (12, 17), (27, 32), (40, 21), (53, 52), (63, 9), (130, 9),
       (141, 44), (154, 14), (167, 32), (180, 26)])


def thumb(s):
    s.layer("Thumb", "Palm", (0, 0))
    p = paint_grip(s, 2)
    p("thumb edge", EDGE,
      "0 24 C20 18 29 46 60 56 C83 64 91 44 77 32 C64 22 65 9 53 4 C33 -5 14 9 4 16",
      "0 24 C32 43 46 23 79 15 C101 10 104 -11 85 -15 C68 -18 60 -12 46 -10 C25 -7 16 13 4 16")
    p("thumb", sun((54, 15), (44, -18), "FFE0AA", "FFBF79", "F18B3D"),
      "0 17 C21 14 38 43 61 50 C76 56 85 44 72 35 C61 26 62 11 50 8 C29 2 21 8 7 -4",
      "0 17 C27 37 46 18 77 10 C94 7 97 -6 82 -10 C68 -12 60 -6 48 -5 C28 -2 21 10 7 -4")
    p("thumb light", "FFF1D3",
      "24 23 C39 40 65 56 73 50 C58 48 40 32 24 23",
      "46 0 C59 -4 80 -14 87 -6 C74 -7 61 1 46 0")
    p("joint", "E48437",
      "56 35 C56 29 61 26 63 26 C60 29 58 31 56 35",
      "66 7 C63 3 62 0 66 -4 C64 0 67 5 66 7")
