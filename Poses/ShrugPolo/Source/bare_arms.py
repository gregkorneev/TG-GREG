"""A single contour from the short sleeve to the wrist. X points along the forearm."""
from math import cos, radians, sin, tan

from hands import EDGE as SKIN, hand
from motion import END, UPPER, solve, through
from polo import BLUE, DEEP, EDGE, INK, NAVY
from rig import bez, keys, line, sun


def arm_layers(scene, arm):
    side = arm.side
    root = "Orbit arm " + side
    scene.layer(root, "Polo", (0, 0), at=(610, 0),
                scale=(-100 if side == "L" else 100, 100))
    scene.layer("Orbit elbow " + side, root, (0, 0), at=arm["elbow"])
    through(scene.current)
    axis = "Orbit forearm " + side
    scene.layer(axis, "Orbit elbow " + side, (0, 0), turn=arm["pitch"])
    through(scene.current)
    hand(scene, arm)
    bare_arm(scene, axis, side)
    p = scene.layer("Skin light " + side, axis, (0, 0), scale=arm["lower_size"])
    through(scene.current)
    p("glint", "FFF3C9", "19 -10 C43 -21 76 -17 110 -11 C81 -13 55 -8 19 -10", alpha=46)
    p("warm edge", "EB8B39", "11 16 C42 20 63 11 89 13 C68 14 25 25 11 16", alpha=50)
    short_sleeve(scene, root, arm)


def short_sleeve(scene, root, arm):
    side = arm.side
    p = scene.layer("Shoulder " + side, root, (0, 0), at=arm["socket"],
                    turn=arm["upper_angle"], scale=arm["upper_size"])
    through(scene.current)
    p("cast shadow", "C66423", "-25 61 L25 56 25 70 C11 68 -17 77 -25 81", alpha=34)
    p("sleeve edge", INK, "-39 1 C-33 -48 23 -52 39 -6 C44 11 43 41 42 65 "
      "C15 60 -11 62 -41 71 C-45 47 -44 20 -39 1")
    p("short sleeve", sun((19, 0), (-23, 62), EDGE, BLUE, NAVY, DEEP),
      "-33 2 C-28 -42 20 -41 33 -3 C37 10 38 37 36 58 C13 55 -13 56 -36 63 "
      "C-39 40 -37 18 -33 2")
    p("piping", EDGE, "-32 0 C-22 -34 17 -44 31 -6 C13 -33 -16 -32 -32 0")
    p("tension", DEEP, "-33 4 C-30 29 -8 35 11 40 C-12 40 -19 37 -26 32 L-17 48 C-30 42 -33 31 -33 4",
      "-33 4 C-30 29 -22 38 1 44 C-10 43 -21 40 -26 35 L-21 48 C-30 42 -33 31 -33 4",
      track=arm.fold(28, 66, 97, 125))
    p("ribbed band", NAVY, "-35 50 C-8 42 16 42 36 46 L36 58 C13 55 -13 56 -36 63")
    p("stitch", BLUE, "-35 51 C-6 41 18 42 36 46 L36 49 C10 45 -11 48 -35 54")


def outline(pose, inset):
    # The elbow is the origin. Offset both bones by the same radius.
    phi = radians(pose["upper_angle"] - pose["pitch"])
    ux, uy = sin(phi), -cos(phi)
    length = UPPER * pose["upper_size"][1] / 100
    wrist = pose["wrist"][0]
    r = 27.5 - inset
    tip = 22 - inset
    bend = radians(90) + phi
    handle = r * 4/3 * tan(bend / 4)
    inside = r * tan(bend / 2)

    def upper(along, out):
        return (along*ux + out*uy, along*uy - out*ux)

    # A tangent arc on the outside and a small fillet at the inner crease.
    return [
        upper(.66*length, r),
        (*upper(.45*length, r+2), *upper(.21*length, r), *upper(0, r)),
        (*upper(-handle, r), -handle, r, 0, r),
        (.42*wrist, r+4, .77*wrist, tip, wrist+2+inset, tip),
        (wrist+6+inset, tip*.5, wrist+9+inset, -tip*.5, wrist+1+1.6*inset, -tip),
        (.84*wrist, -tip, inside+.29*(wrist-inside), -r-3, inside+11, -r),
        (inside, -r, *upper(inside, -r), *upper(inside+11, -r)),
        upper(.66*length, -r),
    ]


def bare_arm(scene, axis, side):
    p = scene.layer("Forearm " + side, axis, (0, 0))
    times = sorted(set(range(0, END+1, 12)) | set(range(28, 85, 4)) | set(range(92, 145, 4)))
    poses = [(t, solve(t, side)) for t in times]
    skin = line((64, -53), (64, 36), "ED9040", "FFBD70", "FFDC9D", "FFBD72", "EE8B38")
    for name, ink, inset in (("outline", SKIN, 0), ("skin", skin, 5)):
        p(name, ink, outline(poses[0][1], inset))
        path = scene.current["shapes"][0]["it"][0]
        path["ks"] = keys(poses, lambda pose: [bez(outline(pose, inset))])
        for key in path["ks"]["k"][:-1]:
            key["o"]["x"] = .045
            key["i"]["x"] = .955
