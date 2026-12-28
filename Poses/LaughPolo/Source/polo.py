"""Navy piqué shirt and bare arms for the Laugh v2 rig."""
from rig import line, mapped, oval, pigment, sun
from sweater import BODY, sleeve

INK = "080F20"
DEEP = "101931"
NAVY = "192641"
BLUE = "2A3E61"
EDGE = "435D84"
SKIN = "923F11"


def torso(s):
    p = s.layer("Polo", pivot=(605, 720),
                turn=[(t, angle) for t, angle, _ in BODY],
                scale=[(t, (100, h)) for t, _, h in BODY])
    p("edge", INK, "490 573 C492 534 558 507 594 497 L636 498 C691 507 749 532 750 576 "
      "L731 723 C713 765 519 766 489 725")
    p("piqué", line((494, 637), (742, 630), DEEP, NAVY, "203054", NAVY, DEEP),
      "497 569 C507 535 560 509 597 506 L635 505 C680 512 739 532 742 572 "
      "L724 719 C700 757 534 762 496 721")
    p("chest", sun((578, 564), (643, 693), "293D60", "1A2845", "14203B"),
      "511 573 C527 540 554 528 597 520 L698 546 688 648 C635 681 561 677 517 661")
    p("armhole", DEEP, "516 546 C549 571 524 624 558 663 L504 651")
    p("fold", DEEP, "699 555 C668 601 691 644 661 684 L721 665")
    p("under arms", INK, "503 640 C561 599 657 607 711 642 L701 734 C623 745 542 732 497 707", alpha=62)
    p("drape", NAVY, "506 727 C577 742 637 699 718 715 L701 732 C661 745 552 750 506 727")
    p("hem", BLUE, "518 730 C559 747 659 739 700 726 C669 742 558 750 518 730")
    collar(s)
    for side in (-1, 1):
        arm(s, side)


def collar(s):
    p = s.layer("Polo collar", "Polo")
    p("shadow", INK, "521 522 C542 501 663 493 693 527 L664 587 613 560 539 588")
    p("neck", SKIN, "552 491 659 492 640 537 600 558 563 541")
    p("warmth", line((598, 509), (602, 562), "B4551F", "F89D50", "FFCB87"),
      "562 502 648 505 C646 540 625 537 600 557 C594 548 567 545 562 502")
    p("placket edge", INK, "578 548 600 560 619 547 618 623 579 624")
    p("button band", line((583, 581), (617, 581), NAVY, "202F50", DEEP),
      "582 552 600 564 615 551 614 619 583 620")
    p("seam", BLUE, "586 553 588 555 588 613 611 614 586 616")
    p("outer fold", INK, "600 557 C626 537 635 521 639 494 L693 520 665 582 627 559 616 570")
    p("right leaf", line((647, 516), (659, 580), "334969", NAVY, "233554"),
      "607 554 C634 533 635 514 643 502 L685 522 663 574 629 552 614 563")
    p("piping", EDGE, "612 553 C635 531 635 521 643 504 C641 523 632 544 612 553")
    p("rim", BLUE, "630 549 661 567 679 535 663 573")
    p("inner fold", INK, "595 556 C578 537 568 514 566 496 L514 527 542 582 572 560 585 567")
    p("left leaf", line((542, 516), (558, 573), EDGE, BLUE, NAVY),
      "586 553 C570 534 566 515 562 503 L522 528 545 573 571 553 583 560")
    p("stitch", EDGE, "527 532 546 567 568 554 545 572", alpha=80)
    p("light", "57749C", "532 524 561 506 C563 519 570 532 577 544 C567 534 561 520 559 511", alpha=62)
    p = s.layer("Polo buttons", "Polo")
    x = 600
    for y in (577, 603):
        p("cast shadow", "060D1D", oval(x, y+2, 8, 8))
        p("rim", line((x-6, y-6), (x+6, y+6), "89A4C3", "405374", "172340"), oval(x, y, 6.8, 6.8))
        p("centre", DEEP, oval(x, y+.3, 4, 4))
        p("thread", "8CA5C4", oval(x, y, 1, 2))
        p("shine", "C1D8EC", oval(x-2, y-4, 2.2, 1))


def arm(s, side):
    # Retain the shoulder, delayed elbow, hand drawings and finger timing
    # from Laugh. Replace the cloth on either side of the elbow.
    name = "L" if side < 0 else "R"
    start = len(s.parts)
    sleeve(s, side)
    parts = {layer["nm"]: layer for layer in s.parts[start:]}
    shoulder = parts["Shoulder " + name]
    shoulder["parent"] = "Polo"
    palm = parts["Hand " + name]
    palm["shapes"] = [g for g in palm["shapes"] if g["nm"] != "cuff shadow"]

    def mirror(path):
        return mapped(path, lambda x, y: (610+side*(x-610), y))

    for layer, draw in ((shoulder, short_sleeve), (parts["Forearm " + name], bare_forearm)):
        s.current = layer
        layer["shapes"].clear()
        draw(s.paint, side, mirror)

    for group in palm["shapes"]:
        if group["nm"] == "palm":
            group["it"][1] = pigment(skin(side, 1), 100)


def short_sleeve(p, side, mirror):
    # The short sleeve overlaps the biceps. A narrow welt follows its slant.
    p("arm edge", SKIN, mirror("689 583 L775 562 C789 594 805 640 800 678 "
                               "C790 718 724 708 709 672"))
    p("upper arm", line((610+side*89, 632), (610+side*184, 607), "D57029", "FFAF62", "FFCB87", "F59447"),
      mirror("697 587 768 571 C782 593 798 641 793 678 C783 712 728 691 716 667"))
    p("sleeve shadow", "B65923", mirror("700 603 778 579 789 616 C756 614 743 628 710 638"), alpha=59)
    p("bounce", "FFE2A8", mirror("779 611 C788 630 790 651 790 669 C787 642 783 630 777 614"))
    p("sleeve edge", INK, mirror("701 528 C752 512 777 555 791 599 C764 604 728 611 692 624 "
                                 "C680 598 675 542 701 528"))
    p("short sleeve", sun((610+side*109, 550), (610+side*160, 621), "354E71", "213351", NAVY, DEEP),
      mirror("704 534 C752 520 775 574 782 594 C749 600 728 605 696 615 C687 582 684 547 704 534"))
    p("lift", EDGE, mirror("692 583 C683 528 722 518 746 543 C713 529 694 546 692 583"))
    p("fold", DEEP, mirror("697 563 C699 594 714 575 748 590 C719 585 715 599 697 603"))
    p("welt", "101A30", mirror("691 602 C719 590 756 585 783 580 L786 594 C755 598 721 607 695 618"))
    p("welt edge", BLUE, mirror("691 602 C720 588 751 585 783 580 C744 589 719 594 692 605"))
    p("stitch", EDGE, mirror("698 612 C722 604 762 594 780 593 C753 599 723 606 699 614"), alpha=55)


def skin(side, scale):
    x = 610+side*50
    return line((x, 673-47*scale), (x, 673+41*scale),
                "FFCF92", "FFDBA2", "FFC17C", "F79C4B", "DD7125")


def bare_forearm(p, side, mirror):
    # The far palm is narrower. Taper the first few points to its width,
    # with rounded overlaps so the wrist can flex without a vertical seam.
    def forearm(d):
        def taper(x, y):
            amount = max(0, min((690-x)/50, 1))
            scale = .90 - (.13 if side < 0 else .015)*amount
            return x, 673+(y-673)*scale
        return mirror(mapped(d, taper))

    p("elbow edge", SKIN, forearm("643 646 C675 651 712 621 755 624 C818 629 818 712 760 718 "
                                  "C713 722 674 697 642 702 C651 690 653 655 643 646"))
    p("skin", skin(side, .90), forearm("631 651 C674 657 715 628 754 630 C807 634 807 707 757 711 "
                                "C709 714 670 691 631 696 C610 686 609 658 631 651"))
    p("elbow shade", "C76420", forearm("709 704 C757 723 801 694 791 656 C812 702 767 727 709 704"), alpha=68)
    p("light", "FFE8B5", forearm("661 654 C712 644 762 615 787 653 C755 631 724 651 661 654"), alpha=75)
    p("wrist", "DC7728", forearm("651 679 C659 687 672 692 686 694 C671 695 656 690 651 679"), alpha=57)
