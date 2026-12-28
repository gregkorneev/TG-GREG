"""Only the outside of each sleeve is visible beyond the display."""
from rig import line, sun

# Pulses arrive from the keyboard in alternating phrases, with a quiet reading pause.
STROKES = {
    "L": (5, 17, 27, 46, 56, 69, 79, 137, 151, 164, 174),
    "R": (11, 22, 32, 41, 51, 62, 75, 83, 131, 145, 157, 169),
}


def typing(scene):
    a, b, c, d, e, f, _ = scene.style["wool"]
    for side, taps in STROKES.items():
        # Draw one sleeve about a local shoulder pivot, then mirror the other.
        scale = -100 if side == "L" else 100
        scene.layer("Orbit sleeve " + side, pivot=(0, 0), at=(610, 8), scale=(scale, 100))
        lift = [(0, (0, 0)), (39, (-2, 2)), (64, (1, -3)), (83, (2, 1)),
                (102, (-7, -17)), (117, (-7, -15)), (135, (1, 3)),
                (159, (2, 0)), (180, (0, 0))]
        roll = {0: 0, 180: 0}
        for t in taps:
            roll.update({t-3: 0, t: 1.6 if t in (32, 79, 83, 137) else 1.1, t+4: 0})
        p = scene.layer("Typing sleeve " + side, "Orbit sleeve " + side,
                        (145, 560), at=lift, turn=sorted(roll.items()))
        p("silhouette", a, "154 556 C239 576 260 655 284 734 C300 779 292 792 276 795 "
          "224 795 186 725")
        p("navy wool", line((232, 725), (286, 705), b, d, e, c, b),
          "190 581 C238 600 260 685 279 739 C292 775 288 788 275 789 221 789")
        p("outer seam", line((246, 657), (286, 770), f, e, d),
          "203 593 C248 616 267 696 283 751 C258 686 243 624 203 593")
        p("crease", b, "236 743 C255 754 268 745 278 727 C275 745 267 746 265 759 "
          "C255 754 248 763 237 772")
        p("cuff light", sun((271, 770), (247, 765), e, c, b),
          "246 780 C253 756 278 749 283 752 C267 758 256 779 246 780")
        p("occlusion", a, "230 644 C262 718 254 781 277 790 226 792", alpha=58)
