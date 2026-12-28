"""Palm-up hand, seen in perspective from just above the thumb."""
from rig import line, sun

EDGE = "A4470B"

# Draw the fingers from back to front. Tips bend and separate as the wrists open.
FINGERS = [
    ("index", "11 -46 C34 -57 46 -69 56 -81 C69 -94 82 -81 74 -67 C60 -45 43 -33 22 -25",
     "11 -46 C29 -59 31 -72 42 -77 C56 -86 67 -67 56 -58 C40 -43 36 -32 22 -25",
     "19 -44 C43 -56 49 -69 59 -78 C69 -87 75 -78 69 -69 C57 -49 43 -38 24 -31",
     "18 -45 C32 -58 35 -70 45 -73 C55 -78 60 -68 52 -61 C38 -49 35 -37 24 -30"),
    ("middle", "19 -40 C45 -50 66 -69 78 -81 C91 -92 105 -77 94 -63 C78 -43 53 -28 27 -17",
     "19 -40 C34 -49 50 -67 62 -70 C77 -74 85 -57 72 -49 C54 -39 47 -25 27 -17",
     "25 -38 C51 -49 70 -68 81 -78 C90 -84 98 -77 90 -66 C73 -44 52 -34 30 -23",
     "24 -38 C39 -48 53 -64 63 -66 C75 -69 76 -58 69 -54 C53 -43 45 -30 29 -23"),
    ("ring", "25 -28 C57 -40 78 -56 88 -65 C102 -77 115 -60 104 -48 C88 -29 62 -15 31 -7",
     "25 -28 C45 -37 59 -53 71 -53 C85 -54 89 -37 76 -31 C57 -22 48 -13 31 -7",
     "30 -26 C60 -36 79 -52 91 -61 C102 -70 107 -59 100 -51 C81 -30 61 -21 34 -12",
     "30 -26 C48 -35 60 -49 71 -48 C81 -48 82 -39 74 -36 C55 -26 46 -17 33 -12"),
    ("little", "27 -16 C56 -22 74 -35 86 -43 C99 -51 109 -36 98 -25 C82 -9 57 0 34 5",
     "27 -16 C49 -22 58 -34 68 -32 C83 -31 81 -16 70 -13 C54 -9 49 0 34 5",
     "33 -13 C60 -20 77 -33 89 -39 C97 -44 102 -36 95 -29 C82 -16 59 -5 34 0",
     "32 -13 C52 -22 59 -29 68 -27 C77 -26 75 -19 68 -18 C53 -13 46 -4 34 0"),
]


def hand(scene, side, wrist, marks):
    name = "Palm " + side
    # Counter-rotate at the wrist so the palm presents to the viewer at the peak.
    size = [(t, round(91 - max(0, angle)*.12, 2)) for t, _, _, _, angle in marks]
    p = scene.layer(name, "Orbit forearm " + side, (0, 0), at=wrist,
                    turn=[(t, hand_angle-axis) for t, _, _, axis, hand_angle in marks],
                    scale=[(t, (n, n)) for t, n in size])
    p("outline", EDGE, "-20 -10 C-22 -37 -10 -50 22 -52 C41 -53 60 -47 64 -28 "
      "C71 -8 49 1 34 8 C24 10 18 10 12 10 8 6")
    p("hand", sun((21, -28), (40, 18), "FFE5AF", "FFC37B", "E67D2B"),
      "-18 -8 C-17 -31 -9 -46 21 -47 C39 -50 57 -45 60 -27 "
      "C65 -11 47 -3 32 3 C24 5 18 6 12 6 8 2")
    for index, (finger, edge, bent, fill, bent_fill) in enumerate(FINGERS):
        delay = (4 if side == "R" else 0) - index
        track = [(0, 0), (38+delay, 0), (65+delay, 1), (107+delay, 1),
                 (128+delay, 0), (180, 0)]
        p(finger + " edge", EDGE, edge, bent, track=track)
        p(finger, line((39, -60), (66, -16), "FFD995", "FFEABC", "FFC47F", "F19442"),
          fill, bent_fill, track=track)
    p("heel", sun((32, -38), (43, 9), "FFE5AE", "FFC57E", "F29544"),
      "2 -43 C18 -46 32 -51 46 -57 C39 -50 39 -46 59 -55 "
      "C42 -41 47 -37 67 -46 C50 -33 54 -29 72 -35 "
      "C52 -20 48 -15 63 -17 C39 3 12 7 4 1")
    p("palm line", "E58938", "19 -21 C33 -25 49 -23 60 -33 C51 -20 28 -20 19 -21")
    p("thumb shadow", "DE7629", "-16 -13 C-24 -34 -3 -64 6 -43 C11 -32 34 -22 28 -14 C17 0 2 -2 -16 -13", alpha=49)
    # The inner thumb overlaps the finger roots, the little finger stays on the outside.
    scene.layer("Thumb " + side, name, (0, -18),
                turn=[(t, round(19 + max(0, angle)*.14, 1)) for t, _, _, _, angle in marks])
    p("thumb edge", EDGE, "-22 -6 C-26 -20 -28 -34 -24 -50 C-21 -66 -32 -72 -21 -78 "
      "C-9 -84 4 -70 5 -54 C6 -40 21 -38 24 -24 C10 -24 -12 -16 -22 -6")
    p("thumb", sun((-9, -49), (22, -29), "FFEAB9", "FFC378", "F29846"),
      "-17 -7 C-24 -26 -21 -36 -19 -50 C-16 -64 -26 -71 -19 -73 "
      "C-10 -77 0 -66 0 -53 C1 -38 19 -37 25 -20 C22 -6 5 0 -5 0")
    p("soft tip", "FFF4D4", "-19 -72 C-8 -80 3 -56 -3 -51 C-4 -60 -10 -73 -19 -72")
    p("crease", "DB762B", "-17 -40 C-14 -45 -11 -46 -7 -46 C-11 -44 -16 -41 -17 -40")
