"""Front elevation of a silver MacBook Pro, viewed over the rear hinge."""
from rig import line, mapped, sun

LID_TOP = 490
CENTRE = 610
OFFSET = (0, 13)


def panel(inset):
    """Nested profiles follow the same shallow perspective and corner radii."""
    x = 358 + inset
    top, bottom = LID_TOP + inset, 790 - inset
    radius = 19 - inset
    r = radius * .55
    left, right = x + 11, 1220 - x - 11
    far = 1220 - x
    return [(x, top+radius),
            (x, top+radius-r, x+radius-r, top, x+radius, top),
            (far-radius, top),
            (far-radius+r, top, far, top+radius-r, far, top+radius),
            (right, bottom-radius),
            (right, bottom-radius+r, right-radius+r, bottom, right-radius, bottom),
            (left+radius, bottom),
            (left+radius-r, bottom, left, bottom-radius+r, left, bottom-radius)]


def notebook(scene):
    # A narrow bottom edge and the dark vent distinguish the hinge from a tablet.
    p = scene.layer("MacBook base", at=OFFSET)
    p("edge", "363B45", "365 780 855 780 855 791 C855 800 847 804 836 804 "
      "384 804 C373 804 365 800 365 791")
    p("cut aluminium", line((610, 785), (610, 803), "737A83", "EBF1F6", "B0B6C0", "737983"),
      "367 782 853 782 853 792 C853 797 847 801 836 801 384 801 C373 801 367 797 367 792")
    p("exhaust", "272B32", "393 781 827 781 825 793 C824 795 821 796 819 796 "
      "401 796 C399 796 396 795 395 793")
    p("hinge", line((611, 787), (611, 795), "080B12", "333740", "535965"),
      "403 787 817 787 815 794 405 794")
    p("lower polish", "E6EAF1", "380 798 841 798 815 800 403 800", alpha=73)
    p = scene.layer("MacBook lid", at=OFFSET)
    p("outline", line((585, 490), (630, 790), "6E717C", "4E535F", "323742"), panel(0))
    p("rim", line((357, 551), (862, 558), "C3C9D0", "F5F7FB", "CDD4DE", "DDE0E4", "A2AAB3"), panel(2.4))
    p("rolled edge", line((610, 492), (610, 789), "FFFFFF", (.11, "CBCFD5"),
                          (.7, "A7ABB3"), (.97, "7A8089"), "555C68"), panel(3.5))
    p("silver", line((586, 486), (654, 791), "DADDE3", (.23, "C7CBD2"),
                     (.58, "B3B7BF"), (.93, "959AA2"), "7F848D"), panel(6.4))
    p("softbox", sun((421, 515), (696, 657), "F6FAFF", "E3E7EF", "BABEC6"),
      panel(7.3), alpha=12)
    p("top light", "FFFFFF", "363 514 C360 498 371 493 383 493 841 493 "
      "C854 493 859 500 858 516 C856 504 852 497 840 497 382 497 C371 497 365 502 363 514", alpha=82)
    p("left catch", "F7FAFC", "362 514 366 521 374 757 370 713", alpha=68)
    p("right catch", "F7FAFC", "857 523 848 764 847 748 853 548", alpha=40)
    p("underside", "5F6571", "375 764 C377 777 381 782 391 782 829 782 "
      "C839 782 843 777 845 764 C845 780 840 786 829 786 391 786 C378 786 375 780 375 764", alpha=65)
    p("rim reflection", "FFFFFF", "378 495 478 494 539 497 425 498",
      "667 495 790 494 841 497 767 498", alpha=[(0, 0), (68, 0), (90, 76), (113, 0), (180, 0)],
      track=[(0, 0), (68, 0), (113, 1), (139, 1), (180, 0)])
    emblem(scene)


def emblem(scene):
    """Bright mirror inlay, with a fine recessed edge and a separate leaf."""
    p = scene.layer("Apple inlay", "MacBook lid", (CENTRE, 640))
    fruit = ("610 626 C600 626 595 617 582 625 C568 634 573 658 584 671 "
             "C594 685 599 676 610 676 C622 676 625 684 635 674 "
             "C640 669 644 661 646 656 C632 651 630 634 642 628 "
             "C635 619 624 619 610 626")
    leaf = "610 620 C608 611 619 601 629 600 C629 612 619 620 610 620"
    for label, path in (("fruit", fruit), ("leaf", leaf)):
        p(label+" recess", "686F7C", mapped(path, lambda x, y: (x, y-1.5)), alpha=66)
        p(label+" bevel", "F9FAFF", mapped(path, lambda x, y: (x, y+1.35)), alpha=78)
        p(label, line((589, 606), (638, 675), "FFFFFF", "EDF0F6", "D9DFE7", "CDD1D9"), path)
    p("polish", "FFFFFF", "580 643 C577 631 586 619 600 626 C587 622 582 638 580 643", alpha=71)
