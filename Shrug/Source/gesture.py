"""A continuous Navy sleeve from the lifting shoulder to the shared wrist."""
from rig import line, sun
from tailoring import button
from hands import hand
from motion import through


def shoulder(scene, arm):
    a, b, c, d, e, f, g = scene.style["wool"]
    side = arm.side
    root = "Orbit arm " + side
    scene.layer(root, "Jacket", (0, 0), at=(610, 0),
                scale=(-100 if side == "L" else 100, 100))
    # The cap follows the jacket. Its lower end meets the elbow from above.
    p = scene.layer("Shoulder " + side, root, (0, 0), at=arm["socket"],
                    turn=arm["upper_angle"], scale=arm["upper_size"])
    through(scene.current)
    fold = arm.fold(28, 66, 97, 125)
    p("armhole", a, "-39 1 C-33 -48 23 -52 39 -6 C50 27 41 89 41 118 "
      "C41 173 -31 176 -39 127 C-46 76 -46 40 -39 1")
    p("broadcloth", line((-40, 39), (41, 31), b, c, e, d, c, b),
      "-33 2 C-28 -42 20 -41 33 -3 C43 28 35 89 35 118 "
      "C36 163 -26 168 -33 124 C-40 80 -40 41 -33 2")
    p("piping", line((-31, -13), (25, 7), e, g, d),
      "-33 2 C-25 -44 24 -41 32 -5 C14 -32 -16 -40 -33 2")
    p("seam", e, "-34 9 C-33 37 -30 62 -34 92 C-35 66 -41 28 -34 9")
    p("tension", b, "-30 45 C-9 66 15 57 32 42 C26 58 6 71 14 80 C0 71 -17 79 -32 85",
      "-28 69 C-3 83 14 93 32 88 C27 95 13 94 18 106 C2 92 -17 91 -32 94", track=fold)
    p("fold", a, "-29 84 C-7 84 22 68 32 60 C26 84 -3 89 -22 109",
      "-33 88 C-14 96 18 102 34 101 C20 107 0 99 -29 103", track=fold)
    p("fold light", f, "-31 66 C-11 71 1 66 11 61 C0 71 -20 73 -31 66",
      "-25 80 C-14 85 -7 87 8 91 C-8 90 -19 86 -25 80", alpha=46, track=fold)
    scene.layer("Orbit elbow " + side, root, (0, 0), at=arm["elbow"])
    through(scene.current)


def forearm(scene, arm):
    a, b, c, d, e, f, _ = scene.style["wool"]
    side = arm.side
    axis = "Orbit forearm " + side
    scene.layer(axis, "Orbit elbow " + side, (0, 0), turn=arm["pitch"])
    through(scene.current)
    hand(scene, arm)
    p = scene.layer("Forearm " + side, axis, (0, 0), scale=arm["lower_size"])
    through(scene.current)
    # At the bend the outside seam continues past the elbow. Inside,
    # a tapering fold replaces the hard circular edge of a separate cuff.
    fold = arm.fold(36, 70, 100, 127)
    p("outline", a, "109 -34 C76 -38 21 -44 4 -40 C-18 -34 -23 -22 -29 -10 "
      "C-42 15 -22 41 0 41 C30 44 81 39 109 34 C116 14 116 -16 109 -34",
      "109 -34 C76 -38 35 -41 8 -40 C-7 -37 -7 -26 -16 -8 "
      "C-30 17 -42 36 0 41 C27 43 81 39 109 34 C116 14 116 -16 109 -34", track=fold)
    p("navy weave", line((60, -39), (60, 39), b, c, e, d, c, b),
      "104 -28 C73 -32 24 -39 8 -34 C-13 -29 -20 -20 -31 -13 "
      "C-41 13 -25 33 0 35 C29 38 83 33 104 28 C110 13 110 -12 104 -28",
      "104 -28 C73 -32 28 -36 8 -34 C-9 -31 -23 -23 -44 -17 "
      "C-53 8 -30 33 0 35 C25 37 83 33 104 28 C110 13 110 -12 104 -28", track=fold)
    p("silk light", sun((77, -17), (14, -18), f, e, d),
      "102 -22 C69 -30 28 -31 4 -23 C31 -23 52 -12 101 -11", alpha=78)
    p("soft fold", b, "-26 18 C1 12 8 -5 34 -7 C14 -7 2 -7 -3 -17 C0 0 -16 11 -26 18",
      "-29 13 C-5 18 16 7 34 0 C17 5 4 1 -15 -7 C1 5 -19 12 -29 13", track=fold)
    p("fold light", e, "-18 22 C-5 19 5 9 9 4 C8 15 -3 22 -18 22",
      "-24 17 C-7 20 4 15 15 10 C7 18 -7 22 -24 17", track=fold)
    p("hem", b, "97 28 C103 14 104 -13 98 -29 105 -28 C111 -13 110 13 104 28")
    p("welt", e, "94 28 C99 12 99 -12 94 -29 C103 -20 103 13 96 28")
    for x in (62, 76, 90):
        button(p, x, 19, 5.4, a, a, c, f, d)
    p = scene.layer("Cuff " + side, axis, (0, 0), at=arm["wrist"])
    through(scene.current)
    p("outline", a, "-12 -32 C-6 -14 -6 10 -12 32 3 31 C11 14 11 -14 3 -31")
    p("linen", line((0, -28), (0, 29), "8291A6", "FAFFFF", "DFE8F2", "9DACBC"),
      "-8 -28 C-4 -13 -4 14 -9 29 1 27 C7 12 7 -13 1 -27")
    p("rim", "8295AB", "-1 -26 C5 -10 4 13 0 26 2 26 C8 10 8 -14 2 -26")
