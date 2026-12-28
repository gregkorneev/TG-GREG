"""GREG in Navy, a chest-up shrug with two independently timed hands."""
import json

from base import CORE, NAME, ROOT
from rig import Scene, fixed, keys, line, sun
from tailoring import jacket, lapels, neckwear, pocket
from expression import portrait
from gesture import shoulder, forearm
from motion import Arm


def suit(scene):
    """Keep the Navy shirt, collar, tie, lapels and kerchief, cut a new rounded bust."""
    a, b, c, d, e, _, _ = scene.style["wool"]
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
    p = scene.paint
    p("outline", a, "484 576 C484 531 531 507 570 490 653 489 C725 508 751 546 745 596 "
      "732 695 C710 745 521 750 490 695")
    p("navy worsted", sun((590, 577), (740, 698), e, d, c, b),
      "492 580 C492 535 534 514 575 499 649 497 C703 519 744 544 737 593 "
      "724 690 C704 734 527 739 498 691")
    p("left panel", line((502, 605), (567, 621), b, e, d, c),
      "493 589 C492 551 532 526 558 513 578 682 564 721 C526 716 502 705 497 689")
    p("armhole L", a, "495 668 501 574 C510 633 526 676 550 693 C531 687 519 681 514 676 525 704", alpha=60)
    p("armhole R", b, "728 563 728 690 702 707 710 665 C699 675 677 682 648 688 C697 667 712 626 728 563")
    p("button fold", b, "566 687 C603 704 644 688 683 676 C661 699 616 702 589 698 605 708 570 700")
    p("lower bevel", e, "579 702 595 724 588 724", alpha=70)
    p("bounce", d, "614 724 C663 720 686 698 712 698 C689 717 634 724 614 724")
    coat["shapes"] = shirt + coat["shapes"]
    neckwear(scene)
    lapels(scene)
    pocket(scene)
    tie = scene.parts[scene.ids["Tie"] - 1]
    tie["ks"]["r"] = keys([(0, .5), (27, -.9), (58, 1.8), (80, -.7), (107, 1.4),
                           (132, -2.3), (144, 1.4), (161, -.7), (180, .5)])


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
