"""Flex the arm from the shoulder, closing the elbow before the final squeeze."""
from motion import sample, smooth
from polo import BLUE, DEEP, EDGE, INK, NAVY, SKIN
from rig import bez, keys, line, mapped, sun

# Both arms have the same thickness. The elbow at the hip projects closer
# to the sleeve, so only its upper-arm length is foreshortened.
CUFF = (794, 572)
ELBOW = (989, 566)
UPPER_LENGTH = {"L": 49, "R": 65}
UPPER_WIDTH = 49
FOREARM_SCALE = (56, 71)


# In polo space. The lower arm's angle is measured from the vertical.
# Frame, upper arm angle, lower arm angle, wrist turn, contraction.
POSES = [
    (0,   0, -10,  -2.8,  .92),
    (12, -2, -11,  -3.6, 1),
    (24,  1, -10,  -2.4,  .88),
    (34, -1, -11,  -3.6, 1),
    (51,  2,  -9,  -2.4,  .84),
    (63,  6,  -7,  -1.2,  .72),
    (78, 20,  -2,   1.2,  .32),
    (96, 29,   6,   2.8,  .06),
    (107, 31,  6,   2.4, 0),
    (116, 21,  3,   1.2,  .12),
    (127, -3, -7,  -0.8,  .68),
    (135, -4,-11,  -4.0, 1),
    (144,  1, -9,  -2.0,  .85),
    (157, -1,-11,  -3.2,  .98),
    (170,  1, -9,  -2.4,  .87),
    (180,  0,-10,  -2.8,  .92),
]


# Keep the elbow moving through intermediate marks during the lift.
TIMES = sorted({row[0] for row in POSES} | set(range(51, 145, 3)))
ANGLES = [(t, *sample(POSES, t)[:3]) for t in TIMES]


# The shoulder is reflected. Keep the resting wrist close to the forearm axis.
# Frame, shoulder rotation, forearm angle in polo space, wrist rotation.
HIP = [(0, -46, 97, 3), (21, -47, 96, 2), (48, -46, 97, 3),
       (92, -44, 99, 5), (117, -45, 98, 4), (135, -48, 94, 1),
       (160, -46.5, 96, 2), (180, -46, 97, 3)]


def arms(s):
    for side, track in (("L", HIP), ("R", ANGLES)):
        resting = side == "L"
        shoulder = "Shoulder " + side
        p = s.layer(shoulder, "Polo", (714, 571),
                    at=(-202, -10) if resting else (0, 0),
                    scale=(-100, 100) if resting else (100, 100),
                    turn=[(t, upper) for t, upper, _, _ in track])
        if not resting:
            smooth(s.current, "r")
        sleeve(p)
        upper_scale = (UPPER_LENGTH[side], UPPER_WIDTH)
        elbow_shift = tuple((end - start) * (scale / 100 - 1)
                            for start, end, scale in zip(CUFF, ELBOW, upper_scale))
        muscle(s, side, shoulder, upper_scale)
        forearm(s, side, shoulder, track, elbow_shift)
        fist(s, side, track)


def sleeve(p):
    p("edge", INK, "690 528 C711 508 761 515 800 539 L797 610 "
      "C755 620 705 617 682 597 C666 580 668 548 690 528")
    p("sleeve", sun((714, 541), (738, 620), "415678", BLUE, NAVY, DEEP),
      "695 532 C718 516 754 524 793 544 L790 603 C753 613 714 614 689 592 C675 579 677 548 695 532")
    p("shoulder light", EDGE, "687 578 C670 544 711 511 756 531 C716 524 685 545 687 578")
    p("fold", DEEP, "688 575 C709 594 738 582 760 603 C724 585 715 612 688 575")
    p("seam", BLUE, "692 586 C712 597 762 605 775 596 C754 611 715 605 692 586")


def muscle(s, side, shoulder, upper_scale):
    p = s.layer("Biceps " + side, shoulder, CUFF, scale=upper_scale)
    if side == "L":
        resting_upper(p)
    else:
        flexed_upper(s, p)
    p("sleeve shadow", "B9501A", "776 542 798 526 C804 560 793 592 806 613 L775 603", alpha=64)
    band(s.layer("Sleeve band " + side, shoulder))


def resting_upper(p):
    # The outside of the relaxed arm runs smoothly from sleeve to elbow.
    p("edge", SKIN, "776 526 C852 525 935 455 1024 507 "
      "C1053 553 1008 604 959 625 C891 648 843 618 775 611")
    p("skin", sun((897, 539), (887, 651), "FFE4AD", "FFC077", "F79843", "D57429"),
      "785 536 C865 531 936 467 1017 516 C1044 550 998 597 951 616 "
      "C893 636 839 609 785 602")
    p("highlight", "FFE9B8", "820 538 C881 518 921 492 979 507 C932 509 865 541 820 538")


def flexed_upper(s, p):
    tension = [(t, k * .56) for t, *_, k in POSES]

    def contour(name, ink, curve):
        # The peak rises under tension while the tendon and elbow stay put.
        def shape(strength):
            def relax(x, y):
                peak = max(0, 1-((x-869)/104)**2)
                shift = max(-14, min(42, (577-y)*.62))
                return x, y + (1-strength)*peak*shift
            return [bez(mapped(curve, relax))]

        p(name, ink, curve)
        path = s.current["shapes"][0]["it"][0]
        path["ks"] = keys(tension, shape)

    contour("silhouette", SKIN, "765 542 C797 543 802 491 855 478 C905 464 931 499 948 530 "
            "C964 538 986 512 1004 532 C1048 574 1011 622 972 623 "
            "C936 623 920 651 855 641 C815 635 792 611 761 608")
    contour("skin", sun((859, 504), (893, 636), "FFE4AD", "FFC077", "F79843", "D57429"),
            "773 547 C808 546 809 494 856 486 C900 477 926 501 940 534 "
            "C967 550 987 521 999 537 C1038 574 1006 613 972 615 "
            "C941 614 910 643 856 632 C821 628 785 599 773 602")
    contour("bevel", "FFE9B8", "811 532 C833 479 897 469 919 515 "
            "C886 486 844 504 811 532")


def band(p):
    p("piping", INK, "765 527 795 536 C792 554 791 590 797 611 L762 613 C751 589 758 552 765 527")
    p("welt", line((772, 525), (773, 620), EDGE, BLUE, NAVY, DEEP),
      "770 535 788 541 C783 555 783 583 789 605 L768 605 C760 584 765 555 770 535")
    p("topstitch", EDGE, "773 537 C770 561 766 585 772 603 C763 584 764 569 773 537")


def forearm(s, side, shoulder, track, elbow_shift):
    # The reflected shoulder reverses the local elbow angle.
    sign = -1 if side == "L" else 1
    p = s.layer("Forearm " + side, shoulder, ELBOW,
                at=elbow_shift, scale=FOREARM_SCALE,
                turn=[(t, sign*(lower-upper)) for t, upper, lower, _ in track])
    if side == "R":
        smooth(s.current, "r")
    p("edge", SKIN, "952 375 L1026 375 C1024 421 1051 460 1043 518 "
      "C1036 569 1043 608 997 620 C958 627 947 602 935 565 "
      "C932 531 924 492 929 451 C935 423 953 408 952 375")
    p("skin", line((927, 486), (1046, 476), "F69B48", "FFD599", "FFC27A", "F8A04D", "CE651D"),
      "960 384 L1018 384 C1019 424 1044 463 1035 516 C1027 563 1038 598 995 612 "
      "C964 620 953 598 943 564 C940 528 931 493 937 453 C943 425 961 409 960 384")
    if side == "L":
        p("elbow blend", line((1007, 590), (1051, 564), "FFCB85", "FFC47E", "FFBB6D"),
          "991 609 C1024 598 1030 567 1028 515 C1030 492 1041 492 1041 515 "
          "C1046 535 1051 566 1031 595 C1021 606 1004 610 991 609")
    p("plane", "E58032", "945 424 C928 501 976 503 970 565 C954 540 917 475 945 424", alpha=24)
    p("tendon", "FFF0BB", "958 424 C941 451 940 483 955 499 C954 474 952 453 958 424", alpha=43)
    p("rim", "FFDC94", "1015 575 C1034 541 1021 493 1030 477 C1033 513 1033 556 1015 575")
    p("elbow", "F9A34A", "952 575 C967 605 1006 609 1019 579 C1015 613 960 624 952 575")


def hip_fist(p):
    """Back of the hand facing out. Draw from the wrist towards the knuckles."""
    # The mirrored forearm points along local -Y, with -X towards the little finger.
    def point(u, v):
        return 989 - v, 395 - u

    def draw(name, ink, curve, alpha=100):
        p(name, ink, mapped(curve, point), alpha=alpha)

    # The thumb tucks behind the index, with only its base visible against the polo.
    draw("thumb edge", SKIN, "-2 -32 C17 -39 13 -73 47 -75 C68 -76 79 -55 80 -42 L23 -16")
    draw("thumb", line(point(30, -61), point(42, -38), "FFDB96", "F79941", "C6611D"),
         "7 -33 C23 -42 20 -65 46 -66 C63 -67 70 -51 74 -42 L21 -24")
    draw("edge", SKIN, "-20 -39 C7 -37 19 -57 48 -59 C73 -62 97 -56 107 -44 "
         "C116 -35 115 -24 112 -18 C124 -7 122 7 116 14 "
         "C120 29 113 39 104 42 C101 54 88 61 73 60 "
         "C40 61 13 39 -20 39")
    draw("back", line(point(-18, -56), point(-23, 62), "CE651D", "F8A04D", "FFC27A", "FFD599", "F69B48"),
         "-21 -29 C8 -28 23 -49 49 -50 C76 -53 96 -47 103 -37 "
         "C109 -28 105 -21 102 -16 C114 -8 115 5 107 13 "
         "C112 24 105 34 96 35 C95 47 84 52 71 51 C41 51 11 31 -21 31 C-23 17 -23 -12 -21 -29")
    draw("heel", "D96921", "0 30 C41 34 79 51 96 33 C91 56 68 56 31 40", 48)
    draw("index ridge", "FFF0C1", "19 -30 C42 -50 88 -53 98 -33 "
         "C76 -45 40 -30 19 -30")
    draw("knuckle plane", "E47D2C", "95 -32 C109 -20 83 -22 98 -8 "
         "C109 5 92 9 97 18 C102 30 83 31 85 39 C84 47 75 48 65 50 "
         "C83 54 96 46 97 36 C108 33 112 22 107 13 "
         "C114 5 115 -6 102 -16 C105 -21 110 -29 102 -37", 66)
    draw("index crease", "B9531D", "112 -20 L112 -14 C105 -14 100 -19 88 -17 C98 -23 104 -18 113 -20")
    draw("middle crease", "BD5D22", "116 10 L115 16 C108 16 100 10 88 10 C98 6 106 11 117 10")
    draw("ring crease", "C36321", "104 36 L103 42 C96 42 91 35 78 34 C90 31 97 37 105 36")
    draw("knuckle light", "FFEDB9", "51 -6 C65 -13 98 -19 104 -3 C92 -11 78 -4 51 -6")
    draw("ring light", "FFDF9D", "61 15 C77 12 94 11 100 24 C88 17 80 21 61 15")


def fist(s, side, track):
    grip = (98, 80) if side == "L" else [(t, (96+4*k, 82-3*k)) for t, *_, k in POSES]
    p = s.layer("Fist " + side, "Forearm " + side, (989, 395),
                turn=[(t, angle) for t, _, _, angle in track], scale=grip)
    if side == "L":
        hip_fist(p)
    else:
        smooth(s.current, "r")
        raised_fist(p)


def raised_fist(p):
    """The knuckles face out, with the thumb tucked on the shoulder side."""
    p("thumb edge", SKIN, "945 313 C924 315 911 326 911 341 C911 366 947 378 951 401 L967 358")
    p("edge", SKIN, "952 411 C950 388 929 376 926 352 "
      "C920 339 919 318 926 307 C930 293 941 286 952 289 "
      "C960 274 979 270 990 280 C1005 274 1019 279 1025 291 "
      "C1040 290 1053 306 1053 326 C1052 359 1028 383 1026 411")
    p("thumb", line((918, 337), (934, 367), "FFDB98", "FFA444", "D06924"),
      "924 326 C918 335 918 347 925 355 C931 362 938 366 942 369 C931 356 927 339 924 326")
    p("back", line((920, 410), (1039, 404), "F69B48", "FFD599", "FFC27A", "F8A04D", "CE651D"),
      "959 411 C958 388 935 364 932 348 C928 334 929 321 934 310 "
      "C937 300 947 295 956 297 C962 283 979 281 990 290 "
      "C1004 283 1015 289 1021 299 C1033 301 1042 312 1043 327 "
      "C1043 358 1020 380 1019 411 C1002 413 977 413 959 411")
    p("knuckle plane", sun((972, 300), (993, 355), "FFE4AD", "FFCD87", "FFB566"),
      "934 310 C937 300 947 295 956 297 C962 283 979 281 990 290 "
      "C1004 283 1015 289 1021 299 C1032 301 1043 311 1042 331 "
      "C1032 320 1023 319 1016 326 C1005 315 995 316 984 323 "
      "C975 314 961 317 954 325 C946 321 937 327 932 333 C931 323 931 316 934 310")
    p("index crease", "C25B20", "950 290 L958 287 C955 303 960 308 956 314 C955 308 948 302 950 290")
    p("middle crease", "BE5A20", "986 280 L994 280 C990 294 994 302 987 309 C990 301 985 297 986 280")
    p("ring crease", "C66222", "1021 291 L1029 294 C1023 304 1024 315 1016 321 C1020 312 1019 303 1021 291")
    p("index light", "FFF0C4", "944 305 C935 309 931 328 939 341 C938 326 946 319 944 305")
    p("middle light", "FFF4D0", "961 306 C963 292 976 289 983 299 C973 296 967 306 961 306")
    p("ring light", "FFE6A8", "996 306 C998 295 1011 295 1015 305 C1005 300 1001 308 996 306")
    p("tendon", "FFE1A4", "959 325 C958 339 969 350 966 367 C959 352 950 339 959 325", alpha=66)
    p("heel", "DD762B", "1037 328 C1047 350 1020 372 1018 393 C1016 364 1033 350 1037 328", alpha=65)
