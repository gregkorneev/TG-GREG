"""A short Burgundy silhouette with both arms tucked around the ribs."""
from knit import DARK, EDGE, INK, LIGHT, SHADE, SHEEN, WINE, neckline, pullover
from rig import fixed, keys, line, mapped, pt, sun


# The upper body leads the chin. Keep the hem planted during the contractions.
BODY = [(0, -3, 104), (10, -1, 96), (23, 1, 104), (37, 1, 95),
        (51, 3, 104), (64, 2, 97), (75, 1, 101), (87, -1, 96),
        (113, -1, 102), (127, 0, 96), (142, 2, 104),
        (157, 0, 96), (169, -2, 101), (180, -3, 104)]


def torso(s):
    pullover(s)
    body = s.current["ks"]
    body.update(p=fixed(body["a"]["k"]),
                r=keys([(t, a) for t, a, _ in BODY]),
                s=keys([(t, [100, h, 100]) for t, _, h in BODY]))
    neckline(s)
    # The collar sits higher in a bust view. Shorten only the opening so
    # the slider clears the thumb; keep the metal tab at its actual size.
    neck = s.parts[s.ids["White crew neck"]-1]["ks"]
    neck["a"] = neck["p"] = fixed([*pt(589, 520), 0])
    neck["s"] = fixed([100, 83, 100])
    s.current["ks"]["p"] = fixed([*pt(586, 594), 0])
    s.current["ks"]["r"] = keys([(0, 6), (16, -9), (31, 8), (44, -10),
                                  (60, 8), (75, -4), (95, 4), (118, 0),
                                  (136, -7), (151, 11), (165, -4), (180, 6)])
    for side in (-1, 1):
        sleeve(s, side)


def sleeve(s, side):
    left = side < 0
    name = "L" if left else "R"
    # Mirror the upper arms, then stagger the forearms over the abdomen.
    def path(d):
        return mapped(d, lambda x, y: (610+side*(x-610), y))
    pivot = (610+side*106, 566)
    p = s.layer("Shoulder " + name, "Pullover", pivot,
                turn=[(t, side*(h-100)*.56) for t, _, h in BODY])
    p("edge", INK, path("695 536 C755 508 787 579 802 655 C815 726 729 752 704 695 "
                         "C691 658 663 556 695 536"))
    p("sleeve", line((610+side*68, 615), (610+side*193, 600), DARK, WINE, LIGHT, WINE, SHADE),
      path("701 542 C751 516 784 601 794 655 C808 719 734 740 711 691 C699 657 673 555 701 542"))
    p("shoulder light", SHEEN, path("696 609 C685 555 701 536 727 543 C697 546 695 584 696 609"), alpha=70)
    p("sheen", EDGE, path("750 565 C767 580 786 625 790 663 C772 631 776 615 750 565"))
    p("fold", DARK, path("697 608 C708 631 732 619 760 648 C743 637 726 646 707 636"))
    p("nap", LIGHT, path("704 621 C717 636 744 622 771 654 C739 631 713 639 704 621"))
    elbow = (610+side*143, 673)
    angle = 11 if left else 3
    delay = 3 if left else 5
    s.layer("Orbit elbow " + name, "Shoulder " + name, elbow,
            turn=[(t+delay if 0 < t < 180 else t, angle+side*(h-100)*(.44 if left else .72))
                  for t, _, h in BODY])
    hand(s, side, name, path)
    p = s.layer("Forearm " + name, "Orbit elbow " + name)
    p("edge", INK, path("651 632 C703 629 740 615 776 627 C823 643 815 715 761 723 "
                        "C729 729 688 719 647 715"))
    p("wool", sun((610+side*113, 640), (610+side*132, 720), EDGE, LIGHT, WINE, DARK),
      path("656 639 C703 637 741 622 774 635 C811 649 809 707 759 715 C725 720 691 711 655 708"))
    p("fold", SHADE, path("668 644 C692 643 711 666 710 691 C701 663 685 659 668 659"))
    p("rim", SHEEN, path("685 642 C722 635 756 625 779 642 C748 633 720 643 685 642"), alpha=61)
    p("lower fold", DARK, path("674 691 C691 709 746 703 761 691 C750 704 734 711 698 709"))
    p("cuff", INK, path("637 628 680 628 C693 649 692 696 679 721 L635 718 C644 683 643 649 637 628"))
    p("knit", line((655, 636), (655, 717), LIGHT, WINE, SHADE, DARK),
      path("644 635 676 634 C687 652 685 696 675 714 L643 711 C650 676 650 653 644 635"))
    for y in range(641, 708, 7):
        off = 4-((y-675)/17)**2
        p("rib", DARK, path([(645+off, y), (677+off, y-1), (677+off, y+1), (645+off, y+2)]), alpha=65)


def hand(s, side, name, path):
    p = s.layer("Hand " + name, "Orbit elbow " + name, (610+side*30, 673),
                turn=[(t, side*(100-h)*.48) for t, _, h in BODY],
                scale=(89, 85) if side < 0 else (98, 96))
    p("outline", "923F11", path("660 646 C628 640 620 612 599 613 C584 614 582 626 596 637 "
      "L545 634 C529 633 522 642 527 654 C512 659 513 676 527 680 C522 692 532 702 546 701 "
      "C550 718 599 711 626 703 L660 702"))
    p("palm", sun((610-side*22, 646), (610+side, 713), "FFE1AE", "FFC689", "FFAD5D", "E77A2B"),
      path("650 651 C623 644 615 614 598 620 C585 624 599 635 612 644 L544 640 "
           "C528 639 527 651 535 657 C520 659 518 675 537 676 C526 683 535 695 550 694 "
           "C558 712 595 704 627 697 L651 696"))
    for d in ("530 654 C546 655 567 660 579 657 C563 663 544 661 529 659",
              "530 674 C551 678 566 680 578 677 C565 683 540 681 528 679",
              "543 692 C558 696 568 697 581 694 C570 700 555 700 545 697"):
        p("crease", "C46B28", path(d))
    p("thumb", "FFF0CA", path("595 626 C599 614 618 632 623 639 C611 631 602 620 595 626"))
    p("index", "FFEEBF", path("533 647 C535 637 563 644 578 647 C561 647 542 643 533 647"))
    p("cuff shadow", "D2742B", path("625 644 L657 650 654 695 619 699 C627 686 629 665 625 644"), alpha=65)
