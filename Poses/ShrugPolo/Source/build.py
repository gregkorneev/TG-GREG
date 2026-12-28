"""A short-sleeved polo on the GREG Shrug v3 rig."""
import json

from base import CORE, NAME, ROOT
from rig import Scene, keys, line, sun
from polo import BLUE, DEEP, EDGE, INK, NAVY, collar
from expression import portrait
from bare_arms import arm_layers
from motion import Arm


def torso(scene):
    # Same waist pivot and breathing as the jacket. Leave the arm roots in polo space.
    p = scene.layer("Polo", pivot=(605, 720))
    body = scene.current["ks"]
    body["r"] = keys([(0, 0), (31, .45), (75, -.75), (104, -.35),
                             (127, .45), (154, -.3), (180, 0)])
    body["s"] = keys([(t, [100, height, 100]) for t, height in
                            [(0, 100), (27, 100.4), (75, 99), (103, 98),
                             (126, 102), (151, 99.6), (180, 100)]])
    p("outline", INK, "484 576 C484 531 531 507 570 490 653 489 C725 508 752 546 744 588 "
      "C737 630 714 650 708 687 C704 732 520 734 511 687 C504 647 484 615 484 576")
    p("piqué", line((496, 607), (734, 605), DEEP, NAVY, "233558", NAVY, DEEP),
      "492 577 C492 535 534 514 575 499 649 497 C703 519 743 544 736 585 "
      "C729 625 707 649 700 686 C697 722 526 723 519 686 C512 646 492 611 492 577")
    p("chest", sun((583, 552), (679, 677), "31466B", "1F3153", NAVY),
      "506 562 C539 514 685 502 713 546 L703 618 C658 670 549 666 520 640")
    p("underarm", DEEP, "727 557 C718 616 692 649 651 669 C676 662 690 652 696 646 "
      "L684 678 C702 657 716 601 727 557")
    p("fold", DEEP, "501 582 C524 640 542 648 562 660 L534 649 546 685 C525 668 517 631 501 582")
    p("reflected light", BLUE, "535 651 C558 673 590 674 624 669 C584 686 554 677 535 651")
    p("drape", NAVY, "524 672 C577 709 638 654 688 650 C653 663 639 680 668 673 "
      "C624 696 563 701 524 672")
    p("waist", DEEP, "519 677 C544 705 670 702 700 678 L699 687 "
      "C681 720 533 716 520 686")
    p("hem", BLUE, "531 690 C558 709 659 709 687 691 C664 711 563 714 531 690")
    collar(scene)


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    torso(scene)
    for side in ("L", "R"):
        arm_layers(scene, Arm(side))
    portrait(scene)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
