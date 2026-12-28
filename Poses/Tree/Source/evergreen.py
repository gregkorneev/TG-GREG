"""A potted spruce with layered boughs, cut-glass star and travelling lights."""
from math import cos, pi, sin

from rig import line, mapped, oval, sun
from winter import gold

CENTER = 160
PINE = "043832"
AMBER = "AC5412"
# Frame, star centre and cant. The lower notch settles over the shoot.
STAR = [(0, 164, 437, 8), (9, 163, 428, 12), (30, CENTER, 518, -4),
        (37, CENTER, 510, 2), (45, CENTER, 513, 0), (86, CENTER, 513, 0),
        (94, CENTER-4, 511, -7), (101, CENTER+2, 513, 3), (110, CENTER, 513, 0),
        (157, CENTER, 513, 0), (163, CENTER, 518, -4), (180, 164, 437, 8)]


def basket(s):
    p = s.layer("Planter", pivot=(0, 0), at=(CENTER, 0))
    p("foot", "4D1C27", "-70 942 70 942 57 1023 C56 1043 -54 1043 -57 1023")
    p("enamel", line((-63, 990), (64, 984), "761128", "E22335", "FF5742", "C11029", "710D23"),
      "-62 949 62 949 50 1020 C47 1032 -46 1032 -50 1020")
    p("inlay", gold((-52, 992), (49, 1009)), "-54 1004 C-24 1014 27 1013 54 1004 52 1012 "
      "C28 1022 -26 1022 -52 1012")
    p("rim", "522223", "-74 933 74 933 73 973 C55 991 -55 991 -73 973")
    p("brass", gold((-68, 941), (58, 966)), "-67 943 67 943 67 970 C42 982 -42 982 -67 970")


def bough(s, name, y, width, height, colors):
    # Wider lower tiers have a flatter pitch. Break the silhouette with
    # uneven tufts and let each upper tier cast a dark scalloped shadow.
    p = s.layer(name, "Fir", (0, 0), at=(0, y), scale=(width*100/110, height*100/188))
    p("outline", PINE,
      "-8 6 C-5 -3 3 -3 6 3 C22 48 49 71 72 86 C79 94 66 99 59 101 "
      "C71 124 93 139 110 148 C116 156 98 172 71 170 "
      "C68 182 47 185 29 179 C19 196 -17 195 -31 179 "
      "C-47 187 -67 182 -72 170 C-95 176 -119 156 -110 148 "
      "C-86 134 -67 113 -62 101 C-75 102 -82 93 -73 86 "
      "C-41 63 -21 33 -8 6")
    p("pine", line((-93, 112), (102, 123), *colors),
      "-3 9 2 8 C15 45 43 73 66 91 C58 95 48 92 43 91 "
      "C57 123 87 146 101 153 C94 164 68 165 58 158 "
      "C58 173 47 179 24 169 C16 189 -19 187 -27 168 "
      "C-42 179 -62 174 -63 158 C-81 169 -99 157 -102 153 "
      "C-77 136 -58 115 -47 91 C-57 96 -65 94 -68 91 C-39 67 -17 42 -3 9")
    p("underside", "004438",
      "-102 153 C-78 159 -52 142 -44 131 C-43 149 -32 160 -19 157 "
      "C1 154 25 138 30 123 C39 150 68 153 73 147 63 141 60 131 "
      "C76 142 92 150 101 153 C89 162 72 162 58 157 "
      "C58 175 46 178 24 169 C10 189 -19 183 -27 168 C-43 180 -61 172 -63 158 "
      "C-78 165 -96 159 -102 153", alpha=59)
    p("left sprays", "77E4A0", "-59 88 C-36 65 -18 39 -6 24 C-13 47 -24 62 -29 77 "
      "C-27 68 -22 62 -18 60 C-25 75 -41 85 -59 88", alpha=67)
    p("needles", "6AEDA0", "-88 149 C-63 131 -38 100 -30 74 C-28 88 -31 100 -41 118 "
      "L-30 111 C-43 131 -66 146 -88 149", alpha=58)
    p("tip light", "8EF7A8", "-45 162 C-22 154 -7 126 -3 112 C0 140 -15 159 -45 162", alpha=38)
    p("right sweep", "03604B", "18 64 C25 86 55 127 78 139 C57 135 43 127 36 122 "
      "L43 132 C26 117 22 95 18 64", alpha=64)


def bauble(p, x, y, r, red=True):
    colors = ("FFAA7A", "FF313B", "CE1024", "70082E") if red else (
        "FFFCDC", "FFE763", "FF9D15", "B14A16")
    edge = "6E1226" if red else "944816"
    p("cast shadow", PINE, oval(x+3, y+6, r+2, r), alpha=65)
    p("crown", gold((x-6, y-r), (x+6, y-r)), [(x-6, y-r-5), (x+5, y-r-5),
                                               (x+7, y-r+5), (x-7, y-r+5)])
    p("glass rim", edge, oval(x, y, r, r))
    p("glass", sun((x-.34*r, y-.4*r), (x+.37*r, y+.71*r), *colors), oval(x, y, r-3, r-3))
    p("window", "FFFCE9", oval(x-.34*r, y-.43*r, .22*r, .17*r), alpha=96)
    p("reflection", "FFF4C1", mapped("0 8 C6 9 13 3 14 -2 C14 5 6 11 0 8",
                                    lambda u, v: (x+u*r/20, y+(v+4)*r/20)), alpha=69)


def cable(p, a, b, c, d, count):
    # Tangent and droop are shared by the wire and the lights on it.
    def strip(w):
        return [a, (*b, *c, *d), (d[0], d[1]+w),
                (c[0], c[1]+w, b[0], b[1]+w, a[0], a[1]+w)]
    p("silk shadow", PINE, strip(10))
    p("gilt cord", gold(a, d), strip(6))

    def point(t):
        weights = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
        x, y = (sum(k*v for k, v in zip(weights, row)) for row in zip(a, b, c, d))
        return round(x), round(y)+3
    return [point((i+.5)/count) for i in range(count)]


def lights(s, row, coords, start):
    # Warm pools of light are vector fills. Shimmer stays within each bulb.
    p = s.layer("Bulbs " + row, "Fir")
    for x, y in coords:
        p("base", "814719", oval(x, y, 11, 11))
        p("amber", sun((x-3, y-4), (x+3, y+8), "FFF9A4", "FFB42B", "F1710B"),
          oval(x, y, 8, 8))
    glow = [(0, 0), (start, 0), (start+6, 100), (start+15, 76), (start+24, 100),
            (146, 90), (162, 0), (180, 0)]
    p = s.layer("Lights " + row, "Fir", opacity=glow)
    for x, y in coords:
        p("halo", "FFCF27", oval(x, y, 27, 27), alpha=15)
        p("warmth", "FFE953", oval(x, y, 18, 18), alpha=39)
        p("light", sun((x, y), (x+11, y+6), "FFFEFD", "FFFDD9", "FFF059"), oval(x, y, 12, 12))


def fir(s):
    basket(s)
    s.layer("Orbit spruce", pivot=(0, 960), at=(CENTER, 0),
            turn=[(0, 0), (28, 0), (33, -.65), (42, .15), (49, 0), (86, 0),
                  (94, -.55), (101, .3), (111, 0), (162, 0), (169, .3), (180, 0)])
    p = s.layer("Fir", "Orbit spruce")
    p("trunk", line((-30, 950), (30, 950), "542135", "C26531", "5C2C20"),
      "-29 872 29 872 27 979 -27 979")
    bough(s, "Lower boughs", 681, 228, 285, ("005040", "159966", "07945B", "00674A", "003B34"))
    bough(s, "Middle boughs", 605, 172, 237, ("03664D", "21BB78", "08AA69", "027B58", "004535"))
    bough(s, "Crown", 534, 117, 187, ("00694F", "36CB87", "0BA766", "00835D", "004936"))
    p = s.layer("Ribbon", "Fir")
    top = cable(p, (-58, 627), (-20, 667), (32, 677), (68, 653), 4)
    middle = cable(p, (-109, 737), (-46, 783), (66, 785), (107, 719), 6)
    bottom = cable(p, (-152, 841), (-75, 899), (100, 909), (161, 850), 8)
    p = s.layer("Ornaments", "Fir")
    for x, y, r in ((-34, 683, 23), (16, 626, 17), (70, 794, 24),
                    (-65, 807, 19), (-114, 909, 23), (16, 928, 24), (132, 827, 18)):
        bauble(p, x, y, r)
    for x, y, r in ((46, 701, 17), (-11, 732, 18), (4, 812, 17), (-124, 815, 16), (94, 918, 19)):
        bauble(p, x, y, r, False)
    lights(s, "crown", top, 88)
    lights(s, "middle", middle, 95)
    lights(s, "lower", bottom, 102)


def star_points(radius):
    points = []
    for i in range(10):
        angle = pi*(i/5-.5)
        r = radius if i % 2 == 0 else .49*radius
        points.append((r*cos(angle), r*sin(angle)))
    return points


def topper(s):
    p = s.layer("Gold star", pivot=(0, 0),
                at=[(t, (x, y)) for t, x, y, _ in STAR],
                turn=[(t, r) for t, _, _, r in STAR],
                scale=[(0, (100, 100)), (89, (100, 100)), (98, (111, 111)),
                       (110, (100, 100)), (180, (100, 100))])
    p("outline", AMBER, star_points(74))
    p("gold", line((-38, -50), (36, 62), "FFF68C", "FFD226", "FFB21A", "D8660D"), star_points(65))
    points = star_points(61)
    facets = ("FFE339", "FFF3A4", "FFBE09", "FF9211", "FFE135",
              "FFB50E", "FF8610", "FFDE30", "FFF7AA", "FFCC12")
    for a, b, color in zip(points, points[1:]+points[:1], facets):
        p("cut", color, [a, b, (0, 0)])
    p("glint", "FFFFEF", "-2 -56 3 -9 22 0 4 2 -5 16 -6 4 -28 -3 -6 -7", alpha=79)
    p = s.layer("Starshine", "Gold star", pivot=(0, 0),
                scale=[(0, (10, 10)), (88, (10, 10)), (99, (121, 121)), (114, (10, 10))],
                opacity=[(0, 0), (89, 0), (95, 100), (103, 100), (114, 0)])
    p("flare", "FFFFD2", "0 -74 C5 -10 8 -6 55 0 C8 4 5 10 0 53 C-5 10 -8 4 -55 0 C-8 -6 -5 -10 0 -74")
