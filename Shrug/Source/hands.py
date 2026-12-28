"""Palm-up hand, seen in perspective from just above the thumb."""
from rig import END, bez, keys, line, sun
from motion import through

EDGE = "A4470B"

# Back to front. For each outline and fill the three contours describe
# an open, half-turned and relaxed finger. The middle view rounds the pad.
FINGERS = [
    ("index",
     ("11 -46 C34 -57 46 -69 56 -81 C69 -94 82 -81 74 -67 C60 -45 43 -33 22 -25",
      "12 -38 C33 -44 54 -54 66 -57 C82 -61 89 -40 73 -35 C60 -31 46 -26 22 -23",
      "13 -31 C40 -38 61 -34 72 -19 C80 -6 65 3 55 -7 C48 -14 34 -17 21 -12"),
     ("19 -44 C43 -56 49 -69 59 -78 C69 -87 75 -78 69 -69 C57 -49 43 -38 24 -31",
      "18 -35 C39 -42 53 -49 67 -53 C79 -55 83 -43 72 -39 C58 -34 41 -29 23 -26",
      "17 -27 C41 -33 59 -29 68 -16 C73 -9 66 -3 59 -10 C45 -20 36 -19 22 -16")),
    ("middle",
     ("19 -40 C45 -50 66 -69 78 -81 C91 -92 105 -77 94 -63 C78 -43 53 -28 27 -17",
      "20 -31 C46 -35 69 -42 81 -42 C101 -42 101 -20 83 -19 C60 -17 49 -12 24 -12",
      "19 -21 C49 -28 71 -16 76 -1 C81 14 65 21 59 9 C55 0 42 -3 26 2"),
     ("25 -38 C51 -49 70 -68 81 -78 C90 -84 98 -77 90 -66 C73 -44 52 -34 30 -23",
      "24 -28 C45 -31 70 -38 82 -38 C95 -38 95 -24 82 -23 C61 -21 44 -16 27 -16",
      "24 -18 C51 -22 69 -10 72 0 C75 11 67 13 63 7 C57 -4 41 -7 28 -3")),
    ("ring",
     ("25 -28 C57 -40 78 -56 88 -65 C102 -77 115 -60 104 -48 C88 -29 62 -15 31 -7",
      "25 -20 C50 -18 70 -27 84 -25 C100 -23 99 -3 83 -3 C64 -3 45 2 30 2",
      "24 -7 C55 -12 72 0 70 16 C69 29 55 30 51 18 C47 10 40 9 25 13"),
     ("30 -26 C60 -36 79 -52 91 -61 C102 -70 107 -59 100 -51 C81 -30 61 -21 34 -12",
      "28 -16 C52 -15 69 -23 84 -21 C94 -20 93 -7 83 -7 C63 -7 45 -3 32 -2",
      "28 -4 C53 -6 67 2 66 15 C65 24 57 24 55 16 C51 6 39 6 27 9")),
    ("little",
     ("27 -16 C56 -22 74 -35 86 -43 C99 -51 109 -36 98 -25 C82 -9 57 0 34 5",
      "24 -6 C47 -4 67 -12 77 -8 C91 -4 88 13 74 13 C56 13 42 15 24 15",
      "20 5 C42 0 62 10 60 26 C59 38 47 38 42 29 C39 23 30 23 17 24"),
     ("33 -13 C60 -20 77 -33 89 -39 C97 -44 102 -36 95 -29 C82 -16 59 -5 34 0",
      "28 -2 C46 0 68 -7 76 -4 C86 -2 83 9 74 9 C54 9 39 11 26 11",
      "25 8 C44 5 57 15 56 25 C55 32 49 33 45 26 C40 19 30 19 21 20")),
]


def finger_timing(delay, index):
    down, up = delay-index, delay+index
    return [(0, 0), (38+down, 0), (57+down, 1), (75+down, 2),
            (101+up, 2), (116+up, 1), (131+up, 0), (END, 0)]


def digit(scene, name, ink, poses, timing):
    paths = tuple(bez(d) for d in poses)
    if len({len(path["v"]) for path in paths}) != 1:
        raise ValueError(f"Incompatible contours for {name}")
    scene.paint(name, ink, poses[0])
    curve = scene.current["shapes"][0]["it"][0]
    curve["ks"] = keys(timing, lambda i: paths[i])
    frames = curve["ks"]["k"]
    for i, (_, pose) in enumerate(timing):
        if pose == 1:
            frames[i-1]["i"]["x"] = .975
            frames[i]["o"]["x"] = .025


def hand(scene, arm):
    side = arm.side
    name = "Palm " + side
    p = scene.layer(name, "Orbit forearm " + side, (0, 0), at=arm["wrist"],
                    turn=arm["palm"], scale=arm["size"])
    through(scene.current)
    fold = arm.fold(36, 74, 102, 133)
    p("outline", EDGE, "-20 -10 C-22 -37 -10 -50 22 -52 C41 -53 60 -47 64 -28 "
      "C71 -8 49 1 34 8 C24 10 18 10 12 10 8 6",
      "-20 -10 C-11 -31 9 -37 29 -35 C52 -35 60 -18 57 0 "
      "C55 22 41 32 23 26 C12 24 4 21 -2 15 -8 11", track=fold)
    p("hand", sun((21, -28), (40, 18), "FFE5AF", "FFC37B", "E67D2B"),
      "-18 -8 C-17 -31 -9 -46 21 -47 C39 -50 57 -45 60 -27 "
      "C65 -11 47 -3 32 3 C24 5 18 6 12 6 8 2",
      "-15 -9 C-7 -29 9 -33 28 -30 C48 -30 56 -16 53 0 "
      "C51 19 38 27 23 22 C12 20 6 17 1 12 -5 9", track=fold)
    for index, (finger, edges, fills) in enumerate(FINGERS):
        # The little finger tucks first and is the last to unfurl.
        track = finger_timing(arm.delay, index)
        digit(scene, finger + " edge", EDGE, edges, track)
        digit(scene, finger, line((39, -60), (66, -16), "FFD995", "FFEABC", "FFC47F", "F19442"),
              fills, track)
    p("heel", sun((32, -38), (43, 9), "FFE5AE", "FFC57E", "F29544"),
      "2 -43 C18 -46 32 -51 46 -57 C39 -50 39 -46 59 -55 "
      "C42 -41 47 -37 67 -46 C50 -33 54 -29 72 -35 "
      "C52 -20 48 -15 63 -17 C39 3 12 7 4 1",
      "-6 -16 C13 -33 37 -35 51 -22 C36 -23 35 -19 51 -16 "
      "C34 -13 36 -8 53 -4 C36 -5 31 3 49 9 "
      "C31 5 23 9 41 17 C22 25 2 13 -3 7", track=fold)
    p("palm line", "E58938", "19 -21 C33 -25 49 -23 60 -33 C51 -20 28 -20 19 -21",
      "15 2 C25 2 30 0 34 -3 C28 5 20 4 15 2", track=fold)
    p("thumb shadow", "DE7629", "-16 -13 C-24 -34 -3 -64 6 -43 C11 -32 34 -22 28 -14 C17 0 2 -2 -16 -13",
      "-8 -14 C0 -21 43 -24 51 -13 C50 -6 34 1 25 -1 C13 -2 -3 -1 -8 -14",
      alpha=49, track=fold)
    thumb(scene, arm)


def thumb(scene, arm):
    scene.layer("Thumb " + arm.side, "Palm " + arm.side, (0, -18), turn=arm["thumb"])
    through(scene.current)
    track = finger_timing(arm.delay, 0)
    digit(scene, "thumb edge", EDGE, (
        "-22 -6 C-26 -20 -28 -34 -24 -50 C-21 -66 -32 -72 -21 -78 "
        "C-9 -84 4 -70 5 -54 C6 -40 21 -38 24 -24 C10 -24 -12 -16 -22 -6",
        "-20 -6 C-24 -24 -17 -47 -7 -57 C1 -65 2 -74 13 -70 "
        "C26 -66 27 -52 20 -40 C16 -33 25 -30 25 -20 C12 -21 -8 -13 -20 -6",
        "-12 -5 C-10 -20 0 -34 21 -38 C31 -40 50 -36 57 -16 "
        "C64 1 50 8 41 -3 C35 -11 29 -10 24 -8 C14 -5 0 -3 -12 -5"), track)
    digit(scene, "thumb", sun((0, -45), (40, -9), "FFEAB9", "FFC378", "F29846"), (
        "-17 -7 C-24 -26 -21 -36 -19 -50 C-16 -64 -26 -71 -19 -73 "
        "C-10 -77 0 -66 0 -53 C1 -38 19 -37 25 -20 C22 -6 5 0 -5 0",
        "-15 -7 C-18 -23 -13 -45 -3 -54 C4 -61 6 -68 12 -65 "
        "C21 -62 22 -51 16 -41 C10 -31 22 -29 23 -18 C25 -5 5 1 -5 -2",
        "-9 -5 C-7 -18 4 -31 22 -33 C34 -34 47 -30 53 -14 "
        "C57 -3 50 1 44 -7 C35 -17 29 -14 22 -11 C9 -4 0 1 -6 -1"), track)
    digit(scene, "soft tip", "FFF4D4", (
        "-19 -72 C-8 -80 3 -56 -3 -51 C-4 -60 -10 -73 -19 -72",
        "7 -62 C14 -71 22 -54 15 -47 C17 -58 11 -63 7 -62",
        "24 -31 C34 -33 47 -23 49 -14 C43 -23 33 -28 24 -31"), track)
    digit(scene, "crease", "DB762B", (
        "-17 -40 C-14 -45 -11 -46 -7 -46 C-11 -44 -16 -41 -17 -40",
        "-1 -41 C2 -44 9 -43 11 -41 C7 -41 4 -43 -1 -41",
        "27 -20 C30 -22 35 -21 37 -17 C34 -19 31 -21 27 -20"), track)
