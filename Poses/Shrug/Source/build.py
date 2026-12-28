"""GREG in Navy, a chest-up shrug with two independently timed hands."""
import json

from base import CORE, NAME, ROOT
from rig import Scene, fixed, keys, line, sun
from tailoring import jacket, lapels, neckwear, pocket
from expression import portrait
from gesture import shoulder, forearm
from motion import Arm


def suit(scene):
    """Fit the Navy jacket while preserving the original shirt and accessories."""
    jacket(scene)
    coat = scene.current
    # Retain the shirt inset from the master. Its perspective matches the two lapels.
    shirt = [g for g in coat["shapes"] if g["nm"] in
             ("poplin", "neck", "warm skin", "fold L", "fold R", "collar shadow")]
    coat["shapes"] = []
    coat["ks"]["p"] = fixed(coat["ks"]["a"]["k"])  # Hem stays in frame.
    coat["ks"]["r"] = keys([(0, 0), (31, .45), (75, -.75), (104, -.35),
                             (127, .45), (154, -.3), (180, 0)])
    coat["ks"]["s"] = keys([(t, [100, height, 100]) for t, height in
                            [(0, 100), (27, 100.4), (75, 99), (103, 98),
                             (126, 102), (151, 99.6), (180, 100)]])
    draw_jacket(scene)
    coat["shapes"] = shirt + coat["shapes"]
    neckwear(scene)
    lapels(scene)
    pocket(scene)
    tie = scene.parts[scene.ids["Tie"] - 1]
    tie["ks"]["r"] = keys([(0, .5), (27, -.9), (58, 1.8), (80, -.7), (107, 1.4),
                           (132, -2.3), (144, 1.4), (161, -.7), (180, .5)])


def draw_jacket(scene):
    a, b, c, d, e, _, _ = scene.style["wool"]
    p = scene.paint
    # A fitted waist with two softly rounded fronts below the fastening.
    p("outline", a, "484 576 C484 531 531 507 570 490 653 489 C725 508 752 546 744 588 "
      "C737 630 715 649 708 687 C704 712 653 722 605 723 "
      "C591 723 584 719 578 714 C571 721 562 722 552 720 "
      "C529 716 514 707 511 687 C506 648 484 615 484 576")
    p("navy worsted", sun((590, 577), (721, 688), e, d, c, b),
      "492 577 C492 535 534 514 575 499 649 497 C703 519 743 544 736 585 "
      "C729 625 707 649 700 686 C697 704 651 714 605 715 "
      "C590 715 583 709 578 702 C572 711 562 714 553 712 "
      "C534 709 521 701 519 686 C514 647 492 611 492 577")
    p("left panel", line((506, 605), (569, 621), b, e, d, c),
      "492 577 C492 544 532 526 558 513 578 682 567 711 "
      "C548 716 522 705 519 686 C514 647 492 611 492 577")
    p("armhole L", a, "504 593 C518 622 524 664 552 686 C541 683 528 675 523 668 "
      "L531 699 C515 679 516 641 504 593", alpha=60)
    p("armhole R", b, "731 565 C720 616 698 661 646 683 C668 679 686 672 699 663 "
      "L693 695 C704 687 727 607 731 565")
    p("button fold", b, "566 687 C603 700 643 685 675 671 C652 691 619 700 584 697 "
      "L602 708 575 701")
    p("lower bevel", e, "580 702 C588 708 594 712 604 715 C593 715 584 711 580 702", alpha=70)
    p("bounce", d, "622 713 C657 708 674 696 692 693 C680 705 647 712 622 713")


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    suit(scene)
    arms = [Arm(side) for side in ("L", "R")]
    for arm in arms:
        shoulder(scene, arm)
    portrait(scene)
    for arm in arms:
        forearm(scene, arm)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
