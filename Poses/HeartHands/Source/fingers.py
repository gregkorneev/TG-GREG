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
        "-7 -10 C2 -16 3 -34 15 -45 C27 -56 45 -59 59 -50 "
        "C65 -47 73 -40 71 -35 C70 -30 65 -29 60 -34 "
        "C43 -51 22 -43 25 -19 C28 3 54 16 68 28 C75 34 70 45 60 40 "
        "C37 30 24 17 1 11",
    )
    draw(
        "palm",
        sun((17, -10), (58, 22), "FFD99F", "FFC17D", "F8A05B"),
        "-7 -9 C3 -9 9 -13 17 -13 C25 -13 30 -12 32 -8 "
        "C36 -8 38 -5 36 -2 C40 3 36 8 32 8 "
        "C28 13 25 10 22 8 C20 7 19 9 20 11 C20 14 14 15 10 12 "
        "C2 9 -2 9 -7 9",
        "-7 -7 C3 -11 6 -34 17 -43 C29 -54 45 -55 58 -48 "
        "C64 -44 70 -39 69 -35 C68 -33 65 -32 62 -36 "
        "C43 -55 19 -44 22 -18 C25 5 53 18 66 30 C72 35 68 41 61 37 "
        "C39 27 22 13 -3 9",
    )
    # As the wrist rolls, the three shorter fingers tuck behind the index.
    for name, rest, raised in (
        (
            "little",
            "32 -9 C33 -7 30 -6 24 -6 C30 -4 35 -6 32 -9",
            "5 -22 C9 -28 16 -29 21 -27 C16 -32 8 -30 5 -22",
        ),
        (
            "ring",
            "36 -3 C35 0 31 0 24 -1 C32 2 38 1 36 -3",
            "10 -32 C15 -37 21 -35 24 -34 C20 -38 13 -39 10 -32",
        ),
        (
            "middle",
            "34 6 C32 9 28 7 23 5 C29 10 34 10 34 6",
            "17 -41 C22 -43 27 -42 30 -41 C25 -45 21 -45 17 -41",
        ),
    ):
        p(name + " crease", "CC682D", rest, alpha=RELAXED)
        p(name + " knuckle", "D77836", raised, alpha=CURLED)
    draw(
        "thumb fold",
        "D07736",
        "8 8 C13 8 18 5 21 7 C23 8 23 11 21 12 C21 11 21 10 20 9 C18 7 13 10 8 8",
        "10 4 C15 1 17 -5 18 -10 C20 -3 23 3 29 7 C23 5 20 0 18 -4 C17 0 15 3 10 4",
    )
    draw(
        "ridge",
        "FFE6BB",
        "0 -7 C8 -7 15 -14 26 -10 C16 -11 12 -5 0 -7",
        "-4 -9 C5 -13 6 -35 23 -45 C10 -34 10 -14 -4 -9",
    )
    p(
        "thumb pad",
        line((26, 4), (26, 18), "FFDFAD", "FFB875"),
        "15 8 C23 0 38 13 54 24 C35 14 26 10 15 8",
        alpha=CURLED,
    )
    p("index light", "FFE3A8", "25 -47 C40 -56 57 -49 63 -41 C52 -49 37 -49 25 -47", alpha=CURLED)
