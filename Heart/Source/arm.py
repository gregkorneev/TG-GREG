"""Tailored Navy sleeve. Each joint uses local axes measured from its pivot."""
from rig import line, sun
from tailoring import button
from motion import SHOULDER, smooth


def upper_arm(s, move):
    a, b, c, d, e, f, _ = s.style["wool"]
    p = s.layer("Shoulder", "Jacket", (0, 0), at=SHOULDER,
                turn=move["shoulder"], scale=move["upper"])
    smooth(s.current, "r", "s")
    p("edge", a, "-31 3 C-27 -37 24 -41 34 -2 C39 29 31 92 36 127 C42 182 -31 194 -37 143 C-41 91 -35 66 -31 3")
    p("cloth", line((-33, 70), (31, 70), b, e, d, c, a),
      "-25 4 C-19 -30 20 -34 27 0 C30 43 23 77 29 129 C36 174 -26 176 -30 141 C-35 99 -30 71 -25 4")
    p("armhole", line((-26, 2), (-16, 88), f, e, d),
      "-29 104 C-29 55 -33 -4 -10 -11 C-24 9 -16 62 -29 104")
    p("underarm", b, "28 36 C30 73 -4 93 -24 111 C-14 111 17 93 28 96")
    p("fold", a, "32 84 C16 119 -2 113 -19 121 C10 120 15 128 34 141")
    p("selvedge", e, "-21 98 C-11 90 5 86 14 86 C-3 92 -12 105 -24 114", alpha=60)


def lower_arm(s, move):
    a, b, c, d, e, f, _ = s.style["wool"]
    s.layer("Orbit elbow", "Jacket", (0, 0), at=move["elbow"], turn=move["axis"])
    smooth(s.current, "p", "r")
    p = s.layer("Forearm", "Orbit elbow", (0, 0), scale=move["sleeve"])
    smooth(s.current, "s")
    p("outline", a, "108 -36 C84 -37 15 -46 -8 -38 C-42 -31 -49 18 -16 34 C13 47 78 39 108 35 C114 17 116 -24 108 -36")
    p("broadcloth", line((58, -38), (58, 37), b, c, d, e, c, b),
      "103 -30 C75 -32 16 -39 -6 -32 C-35 -25 -40 14 -12 28 C11 39 76 33 103 29 C107 13 109 -15 103 -30")
    p("glow", sun((74, 16), (21, 10), f, e, d),
      "101 22 C57 32 16 27 1 24 C30 22 47 9 101 10", alpha=80)
    p("crease", b, "-7 32 C17 29 24 6 43 0 C17 2 16 -1 13 -12 C11 12 -2 13 -7 32")
    p("crease edge", e, "5 27 C9 19 16 7 30 6 C22 12 16 27 5 27")
    p("seam", e, "94 29 C100 7 100 -15 94 -30 C104 -18 103 17 96 29")
    p("turned hem", b, "99 29 C103 12 104 -13 99 -30 L105 -30 C108 -15 108 14 104 29")
    p("rim", d, "2 -32 C18 -36 57 -38 93 -31 L91 -29 C68 -31 35 -33 2 -32")
    for x in (62, 75, 88):
        button(p, x, -21, 5, a, a, c, f, d)


def cuff(s, move):
    p = s.layer("Shirt cuff", "Orbit elbow", (0, 0), at=move["wrist"])
    smooth(s.current, "p")
    p("cuff shadow", "091122", "-11 -31 C-6 -14 -6 10 -12 32 L4 31 C11 15 10 -18 4 -30")
    p("linen", line((0, -28), (0, 29), "79869C", "DFE8F2", "FFFFFF", "B3C1D5"),
      "-8 -28 C-4 -13 -3 14 -9 29 L2 28 C8 12 7 -18 2 -27")
    p("rim", "8591AC", "0 -26 C6 -10 5 13 1 27 L3 27 C8 10 8 -14 2 -26")
