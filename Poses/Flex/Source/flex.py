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
    (0,   0, -10, -7,  .92),
    (12, -2, -11, -9, 1),
    (24,  1, -10, -6,  .88),
    (34, -1, -11, -9, 1),
    (51,  2,  -9, -6,  .84),
    (63,  6,  -7, -3,  .72),
    (78, 20,  -2,  3,  .32),
    (96, 29,   6,  7,  .06),
    (107, 31,  6,  6, 0),
    (116, 21,  3,  3,  .12),
    (127, -3, -7, -2,  .68),
    (135, -4,-11,-10, 1),
    (144,  1, -9, -5,  .85),
    (157, -1,-11, -8,  .98),
    (170,  1, -9, -6,  .87),
    (180,  0,-10, -7,  .92),
]


# Keep the elbow moving through intermediate marks during the lift.
TIMES = sorted({row[0] for row in POSES} | set(range(51, 145, 3)))
ANGLES = [(t, *sample(POSES, t)[:3]) for t in TIMES]


# The second arm uses the same drawing reflected at the shoulder.
# Frame, shoulder rotation, forearm angle in polo space, wrist rotation.
HIP = [(0, -46, 97, 15), (21, -47, 96, 13), (48, -46, 97, 15),
       (92, -44, 99, 17), (117, -45, 98, 16), (135, -48, 94, 12),
       (160, -46.5, 96, 14), (180, -46, 97, 15)]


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
    p("contact shade", "CC5F20", "956 410 C978 397 1001 421 1022 399 L1016 380 960 385", alpha=65)


def fist(s, side, track):
    grip = (98, 80) if side == "L" else [(t, (96+4*k, 82-3*k)) for t, *_, k in POSES]
    p = s.layer("Fist " + side, "Forearm " + side, (989, 395),
                turn=[(t, angle) for t, _, _, angle in track], scale=grip)
    if side == "R":
        smooth(s.current, "r")
    p("edge", SKIN, "947 404 C929 396 915 382 918 367 C908 358 909 344 917 336 "
      "C910 321 919 308 929 307 C929 295 943 284 963 286 "
      "C976 275 992 276 1005 285 C1021 282 1035 296 1041 312 C1055 332 1051 371 1032 394 "
      "L1024 401 C1007 414 961 413 947 404")
    p("palm", sun((1007, 318), (969, 412), "FFE3AA", "FFC27D", "F69843", "DB7022"),
      "952 399 C935 391 922 383 927 365 C914 355 916 345 925 337 "
      "C918 324 927 313 937 313 C938 302 948 292 966 293 "
      "C979 284 992 284 1003 293 C1020 289 1030 304 1034 316 C1046 337 1043 369 1026 389 "
      "L1022 398 C1000 414 969 405 952 399")
    p("knuckle light", "FFE6B1", "967 297 C979 283 997 287 1000 296 C988 292 979 299 967 297")
    p("knuckle", "FFE4AC", "1006 295 C1023 287 1037 315 1036 332 C1028 306 1017 300 1006 295")
    p("pinky", "BD591F", "930 374 C951 395 972 374 965 364 C980 377 953 406 930 374")
    p("fold", "AB4717", "919 360 C942 368 965 370 965 355 C971 370 954 378 922 366")
    p("fold", "AB4717", "918 332 C942 339 967 345 971 329 C982 347 949 353 919 338")
    p("fold", "BD5D22", "930 306 C944 313 969 316 976 309 C976 324 941 321 929 312")
    p("index light", "FFE8B8", "926 325 C930 312 946 322 958 324 C945 326 934 318 926 325")
    p("middle light", "FFE8B8", "920 350 C923 337 938 346 956 348 C942 351 929 343 920 350")
    p("thumb shadow", "BB531D", "1019 320 C1032 343 1014 365 985 381 C957 396 941 369 951 354 "
      "C970 332 977 326 989 313")
    p("thumb", sun((972, 340), (1003, 374), "FFDC9E", "FFB25D", "E98228"),
      "1019 321 C1024 344 1007 357 981 374 C964 385 947 367 958 354 "
      "C977 333 981 311 997 311 C1008 310 1017 314 1019 321")
    p("thumb light", "FFECBE", "958 362 C959 351 979 330 983 325 C981 342 963 353 958 362")
    p("palm crease", "D7782D", "991 394 C1001 381 1014 380 1028 366 C1020 379 1010 381 991 394")
