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
        "-7 -10 C0 -14 2 -28 11 -36 C19 -45 29 -48 40 -45 "
        "C47 -43 54 -37 53 -32 C53 -28 48 -26 44 -30 "
        "C34 -40 19 -36 21 -17 C23 -3 40 6 50 14 C56 18 52 26 44 23 "
        "C24 13 17 11 1 11",
    )
    draw(
        "palm",
        sun((15, -8), (41, 10), "FFD99F", "FFC17D", "F8A05B"),
        "-7 -9 C3 -9 9 -13 17 -13 C25 -13 30 -12 32 -8 "
        "C36 -8 38 -5 36 -2 C40 3 36 8 32 8 "
        "C28 13 25 10 22 8 C20 7 19 9 20 11 C20 14 14 15 10 12 "
        "C2 9 -2 9 -7 9 C-7 3 -7 -3 -7 -9",
        "-9 -7 C1 -11 4 -27 13 -34 C21 -43 30 -45 39 -43 "
        "C46 -41 52 -36 51 -32 C51 -30 48 -29 46 -32 "
        "C33 -45 16 -37 19 -16 C21 -1 40 9 49 16 C53 19 50 23 45 21 "
        "C25 10 15 8 -3 9 C-2 4 -5 -4 -9 -7",
    )
    # As the wrist rolls, the three shorter fingers tuck behind the index.
    for name, rest, raised in (
        (
            "little",
            "32 -9 C33 -7 30 -6 24 -6 C30 -4 35 -6 32 -9",
            "4 -19 C7 -24 12 -24 16 -23 C12 -26 7 -26 4 -19",
        ),
        (
            "ring",
            "36 -3 C35 0 31 0 24 -1 C32 2 38 1 36 -3",
            "8 -27 C12 -31 16 -30 21 -29 C17 -32 11 -33 8 -27",
        ),
        (
            "middle",
            "34 6 C32 9 28 7 23 5 C29 10 34 10 34 6",
            "14 -33 C19 -36 23 -35 28 -35 C23 -38 17 -38 14 -33",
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
        "-4 -9 C4 -13 5 -28 18 -35 C9 -27 6 -12 -4 -9",
    )
    p(
        "thumb pad",
        line((23, 1), (23, 14), "FFDFAD", "FFB875"),
        "17 6 C24 -1 33 7 44 14 C33 10 25 6 17 6",
        alpha=CURLED,
    )
    p("index light", "FFE3A8", "24 -41 C35 -45 45 -40 48 -34 C42 -39 33 -41 24 -41", alpha=CURLED)
