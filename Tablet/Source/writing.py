"""Pick up a magnetically docked Pencil, write two short lines and put it back."""
from rig import line, sun

GRIP = (678, 490)  # Local pivot of the fingers, in drawing units.
DOCK = (742, 490, 0, 100, -64)
# Frame, grip x/y, pitch, projected length (%) and slide through the fingers.
# Between the pickup and the first stroke, the tip turns toward the display.
MOTION = [
    (0, *DOCK), (43, *DOCK),
    (50, 746, 470, -2, 99, -54), (55, 763, 473, -12, 86, -15),
    (66, 765, 497, -53, 65, 68),
    (72, 753, 515, -56, 65, 68), (77, 763, 499, -52, 66, 68),
    (82, 777, 522, -58, 67, 69), (89, 805, 493, -49, 67, 68),
    (93, 812, 507, -52, 66, 68), (100, 760, 516, -58, 67, 68),
    (105, 774, 501, -53, 66, 68), (110, 788, 523, -57, 67, 69),
    (118, 815, 501, -47, 65, 67), (123, 820, 499, -46, 65, 67),
    (134, 763, 473, -12, 86, -15), (140, 746, 471, -2, 99, -54),
    (145, *DOCK), (180, *DOCK)
]


def write_note(s):
    travel = [(t, (x-GRIP[0], y-GRIP[1])) for t, x, y, *_ in MOTION]
    s.layer("Orbit Grip", pivot=GRIP, at=travel)
    palm(s)
    pencil(s)
    fingers(s)


def pencil(s):
    # Keep the shaft and its nib rigid around their long axis.
    tilt = [(t, angle) for t, _, _, angle, _, _ in MOTION]
    length = [(t, (pct, 100)) for t, _, _, _, pct, _ in MOTION]
    slide = [(t, (dx, 0)) for t, _, _, _, _, dx in MOTION]
    s.layer("Orbit Pencil", "Orbit Grip", GRIP, turn=tilt)
    p = s.layer("Apple Pencil", "Orbit Pencil", GRIP, scale=length, at=slide)
    p("profile", "677180", "396 487 L425 479 790 479 C807 479 809 501 791 501 L426 501 396 493 C393 492 393 488 396 487")
    p("barrel", line((606, 480), (606, 500), "DAE4F2", "FFFFFF", "FBFBFA", "E9ECF2", "A5AFBE"),
      "421 482 L428 480 792 480 C805 480 806 499 792 499 L429 499 421 497")
    p("flat", "FFFFFF", "429 482 788 482 C794 482 797 483 798 486 L425 486", alpha=72)
    p("nib", line((408, 483), (408, 497), "CBD1D7", "FFFFFF", "E9EAEB", "9DA5B2"),
      "396 488 L422 482 422 497 396 492 C394 491 394 489 396 488")
    p("tip", "E1E4E6", "396 488 400 487 400 493 396 492 C394 491 394 489 396 488")
    p("nib join", "A7AFBA", "422 482 C420 484 420 496 422 497 L424 497 C422 492 422 487 424 482")
    p("end", "FFFEFA", "788 481 C802 480 805 495 794 497 C801 492 798 484 788 481")
    p("underlight", "9EA8B8", "431 497 792 497 789 499 429 499", alpha=58)


# Approach from behind the display. The grip closes while the Pencil is still docked.
REACH = [(0, (-32, 124)), (27, (-32, 124)), (37, (5, 19)), (43, (0, 0)),
         (145, (0, 0)), (151, (6, 19)), (163, (-32, 124)), (180, (-32, 124))]
CURL = [(0, 0), (35, 0), (43, 1), (146, 1), (154, 0), (180, 0)]


def palm(s):
    # The cuff lags the tip. The wrist changes angle less than the stylus does.
    a, b, c, d, e, f, _ = s.style["wool"]
    p = s.layer("Writing hand", "Orbit Grip", GRIP, at=REACH,
                turn=[(0, 0), (43, 0), (54, -4), (68, -14), (90, -10),
                      (101, -15), (119, -9), (136, -4), (145, 0), (180, 0)])
    p("sleeve outline", a, "712 529 C744 502 757 506 770 534 C807 605 782 646 695 658 L656 650")
    p("Navy", line((727, 590), (797, 563), b, d, e, d, c),
      "719 534 C746 512 756 516 765 538 C799 610 774 639 695 650 L669 647")
    p("satin", f, "759 531 C782 566 787 606 761 625 C777 608 779 570 759 531")
    p("elbow", c, "772 574 C775 620 743 638 691 639 L702 613 C722 620 760 592 772 574")
    p("fold", b, "723 565 C754 572 768 570 775 557 C764 581 742 572 729 582")
    p("cuff edge", b, "685 532 748 496 767 533 705 566")
    p("cotton", line((696, 544), (761, 519), "B7C8D6", "FFFFFF", "FCFDFD", "8594AC"),
      "691 533 746 502 760 531 707 558")
    p("outer hand", "A44B13",
      "643 489 C644 470 653 454 672 452 C691 448 704 450 717 457 C738 467 744 477 750 503 L753 520 C739 535 718 547 699 551 C684 535 675 534 664 522 C650 510 641 504 643 489")
    p("skin", sun((686, 465), (718, 542), "FFE3B7", "FFCA8D", "F8A451", "DC7329"),
      "648 490 C648 470 660 459 674 457 C704 451 722 462 733 477 C741 488 744 503 747 518 C737 529 717 541 701 545 C687 529 678 529 665 515 C652 502 648 503 648 490")
    p("palm shadow", "D47124",
      "660 496 C689 481 721 497 734 493 C735 509 730 523 719 530 L695 532")
    p("thumb", line((646, 497), (708, 520), "FFD495", "FFBD79", "E18034"),
      "650 494 C639 491 633 507 643 516 C663 534 679 524 701 541 C717 534 710 498 693 497")
    p("thumb crease", "BF5B16", "664 516 C682 514 695 522 700 531 C693 525 679 519 664 516")
    p("wrist light", "FFDC9E", "729 473 C739 484 744 503 744 514 L740 518 C742 507 734 488 729 473")


def fingers(s):
    # The front knuckles occlude the barrel, the thumb rests on its other side.
    p = s.layer("Pencil grip", "Writing hand", GRIP)
    p("ring edge", "A6541D",
      "693 466 C710 459 727 472 728 490 C729 498 719 503 709 494",
      "693 466 C713 459 725 472 727 496 C728 509 711 513 704 504", track=CURL)
    p("ring", line((707, 475), (719, 508), "FFCB84", "FFBF7B", "E88938"),
      "699 466 C717 466 723 479 724 489 C724 498 711 497 708 485",
      "699 466 C716 465 723 479 723 496 C724 507 711 508 707 498", track=CURL)
    p("middle edge", "AA5118",
      "674 457 C686 447 705 456 710 471 C715 488 704 497 691 489 C685 486 680 475 677 463",
      "674 457 C692 445 709 459 709 480 C710 508 692 515 682 502 C680 497 679 480 677 463", track=CURL)
    p("middle", line((689, 456), (695, 505), "FFDFAB", "FFD19A", "FCAD66", "E17C2E"),
      "678 458 C694 453 702 463 706 473 C711 485 698 492 691 483 C687 478 685 463 678 458",
      "678 458 C696 451 707 465 705 482 C705 504 691 510 686 498 C682 489 687 467 678 458", track=CURL)
    p("light", "FFECCA", "686 457 C699 459 702 467 701 475 C698 468 694 460 686 457")
    p("index rim", "A35416",
      "684 455 C670 444 654 449 643 460 C630 471 621 490 635 494 C646 499 660 486 667 478 C679 466 683 478 689 469",
      "684 455 C670 444 650 453 644 468 C637 482 638 509 654 510 C672 512 668 487 678 482 C684 479 685 481 689 469", track=CURL)
    p("index", line((657, 453), (668, 506), "FFE5BB", "FFD495", "FFB973", "E98938"),
      "681 457 C668 449 658 454 647 464 C635 473 627 487 637 490 C646 493 657 481 664 474 C674 465 682 473 688 466",
      "681 457 C669 449 654 456 648 470 C643 483 642 505 655 505 C667 506 665 482 674 479 C682 476 687 473 688 466", track=CURL)
    p("rim light", "FFF1CC",
      "674 455 C658 452 643 472 637 479 C641 463 658 451 674 455",
      "674 455 C658 454 652 470 647 485 C646 466 659 450 674 455", track=CURL)
