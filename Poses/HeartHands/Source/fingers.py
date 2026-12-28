"""Corresponding Bézier contours from a relaxed hand to half of a heart."""

from rig import line, sun

JOIN = [(0, 0), (17, 0), (53, 1), (135, 1), (168, 0), (180, 0)]
RELAXED = [(0, 100), (17, 100), (24, 0), (161, 0), (168, 100), (180, 100)]
CURLED = [(0, 0), (45, 0), (52, 100), (136, 100), (142, 0), (180, 0)]


def hand(p):
    # Clockwise from the radial side of the wrist, around the index tip,
    # the first web space, the thumb and back to the heel of the hand.
    def draw(name, ink, rest, raised):
        p(name, ink, rest, raised, track=JOIN)

    draw(
        "edge",
        "914318",
        "-5 -11 C3 -11 9 -15 17 -15 C25 -15 31 -14 33 -10 "
        "C37 -10 40 -6 39 -2 C42 3 38 10 33 10 "
        "C30 14 26 14 23 11 C22 10 22 10 22 11 C22 16 14 17 9 14 "
        "C2 11 -1 11 -4 11",
        "-7 -10 C0 -14 1 -25 10 -32 C18 -38 26 -40 34 -38 "
        "C40 -37 47 -33 46 -28 C46 -24 42 -22 39 -25 "
        "C32 -32 20 -29 22 -16 C24 -5 37 0 44 7 C49 13 44 19 37 16 "
        "C17 5 10 11 1 11",
    )
    draw(
        "palm",
        sun((15, -8), (41, 10), "FFD99F", "FFC17D", "F8A05B"),
        "-7 -9 C3 -9 9 -13 17 -13 C25 -13 30 -12 32 -8 "
        "C36 -8 38 -5 36 -2 C40 3 36 8 32 8 "
        "C28 13 25 10 22 8 C20 7 19 9 20 11 C20 14 14 15 10 12 "
        "C2 9 -2 9 -7 9",
        "-9 -7 C1 -11 3 -24 12 -30 C19 -36 27 -38 34 -36 "
        "C40 -35 45 -33 44 -28 C44 -26 42 -25 40 -27 "
        "C31 -35 17 -30 20 -15 C22 -3 36 2 42 8 C46 12 43 16 38 14 "
        "C19 3 10 10 -3 9",
    )
    # As the wrist rolls, the three shorter fingers tuck behind the index.
    for name, rest, raised in (
        (
            "little",
            "32 -9 C33 -7 30 -6 24 -6 C30 -4 35 -6 32 -9",
            "4 -17 C7 -22 11 -22 15 -21 C11 -24 6 -23 4 -17",
        ),
        (
            "ring",
            "36 -3 C35 0 31 0 24 -1 C32 2 38 1 36 -3",
            "8 -24 C12 -28 16 -27 21 -26 C17 -29 11 -30 8 -24",
        ),
        (
            "middle",
            "34 6 C32 9 28 7 23 5 C29 10 34 10 34 6",
            "14 -29 C19 -32 23 -31 28 -31 C23 -34 17 -34 14 -29",
        ),
    ):
        p(name + " crease", "CC682D", rest, alpha=RELAXED)
        p(name + " knuckle", "D77836", raised, alpha=CURLED)
    draw(
        "thumb fold",
        "D07736",
        "8 8 C13 8 18 5 21 7 C23 8 23 11 21 12 C21 11 21 10 20 9 C18 7 13 10 8 8",
        "12 4 C18 2 18 -2 19 -7 C21 -3 24 0 28 2 C25 1 22 0 20 -3 C20 0 17 3 12 4",
    )
    draw(
        "ridge",
        "FFE6BB",
        "0 -7 C8 -7 15 -14 26 -10 C16 -11 12 -5 0 -7",
        "-4 -9 C4 -13 4 -25 17 -31 C7 -24 6 -12 -4 -9",
    )
    p(
        "thumb pad",
        line((23, 1), (23, 14), "FFDFAD", "FFB875"),
        "19 5 C25 -2 30 3 39 8 C33 5 25 4 19 5",
        alpha=CURLED,
    )
    p("index light", "FFE3A8", "24 -35 C32 -38 41 -34 42 -29 C38 -33 32 -35 24 -35", alpha=CURLED)
