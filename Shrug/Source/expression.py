"""Pose the original GREG portrait frontally and play a quizzical reaction."""
from portrait import face
from rig import UNIT, fixed, keys, line, pt

# Head movement trails the upward motion of the shoulders. 7.5 degrees is upright.
HEAD = [
    (0, 5, 6, 12.5), (19, 6, 4, 13.3), (38, 4, 7, 11.7),
    (69, -4, -14, 5.2), (84, -6, -12, 4.4), (104, -4, -6, 6.1),
    (119, -1, -13, 7.3), (137, 7, 10, 14.2), (153, 4, 3, 11.4),
    (169, 5, 6, 12.7), (180, 5, 6, 12.5),
]
LOOK = [(0, 0, 0), (28, 0, 0), (37, -5, 1), (70, -5, 2), (81, 4, 1),
        (100, 4, 1), (110, 0, 0), (130, 0, -2), (148, 0, 0), (180, 0, 0)]
BLINK = [(0, 102), (39, 100), (44, .15), (46, .15), (53, 100),
         (97, 98), (104, .15), (105, .15), (113, 104), (141, 101), (180, 102)]
LIDS = [(0, 0), (40, 0), (44, 100), (46, 100), (51, 0),
        (100, 0), (104, 100), (105, 100), (110, 0), (180, 0)]


def frontal(item):
    """Sample the same front view as Tablet. Leave the master character untouched."""
    if isinstance(item, list):
        for value in item:
            frontal(value)
    elif isinstance(item, dict):
        if item.get("a") == 1 and "k" in item:
            values = min(item["k"], key=lambda key: abs(key["t"] - 54))["s"]
            item.update(fixed(values[0] if len(values) == 1 else values))
        else:
            for value in item.values():
                frontal(value)


def eyes(scene, layers, side):
    left = side == "L"
    eye = layers["Eye " + side]["ks"]
    x, y, _ = eye["a"]["k"]
    eye["p"] = keys([(t, [round(x+dx*UNIT, 2), round(y+dy*UNIT, 2), 0]) for t, dx, dy in LOOK])
    eye["s"] = keys([(t, [100, h, 100]) for t, h in BLINK])
    if left:
        lid = layers["Lid L"]["ks"]
    else:
        p = scene.layer("Lid R", "Orbit R", (650.8, 419.5))
        p("crease", "F4A661", "620 425 C633 415 663 411 680 424 C665 415 641 417 620 425")
        p("lid", "402112", "621 421 C637 409 665 409 681 420 C685 424 681 427 677 426 C658 417 642 417 625 427 C620 427 618 424 621 421")
        lid = scene.current["ks"]
    lid.update(p=eye["p"], o=keys(LIDS))
    # Inner ends lift together, the outer ends and timing remain asymmetric.
    brow = layers["Brow " + side]["ks"]
    bx, by, _ = brow["a"]["k"]
    tilt, height = (-21, -12) if left else (22, -17)
    lead = 0 if left else 4
    arc = [(0, 1), (23, .87), (40, .84), (56+lead, 0), (80, .12), (100, -.07),
           (118+lead, 1.22), (139, 1.02), (161, .90), (180, 1)]
    brow["p"] = keys([(t, [bx, round(by+height*w*UNIT, 2), 0]) for t, w in arc])
    brow["r"] = keys([(t, round(tilt*w, 2)) for t, w in arc])


def portrait(scene):
    start = len(scene.parts)
    face(scene)
    parts = scene.parts[start:]
    frontal(parts)
    layers = {part["nm"]: part for part in parts}
    head = layers["Head"]
    del head["parent"]
    head["ks"].update(p=keys([(t, [*pt(610+x, 345+y), 0]) for t, x, y, _ in HEAD]),
                      r=keys([(t, angle) for t, _, _, angle in HEAD]))
    layers["Chestnut quiff"]["ks"]["r"] = keys([
        (0, 0), (21, -.55), (43, .2), (67, .7), (95, -.25),
        (122, -.6), (140, .65), (157, -.35), (180, 0)])
    for side in ("L", "R"):
        eyes(scene, layers, side)

    # Retain the mouth placement and skin tones. Ease a crooked lip into a smile.
    scene.current = layers["Smile"]
    scene.current["shapes"] = []
    scene.current["ks"]["s"] = fixed([100, 100, 100])
    track = [(0, 0), (38, 0), (68, 1), (101, 1), (127, 0), (180, 0)]
    scene.paint("lip", "FFDBAE",
                "549 491 C562 487 579 494 599 489 C593 500 565 497 549 491",
                "549 485 C564 508 594 498 599 476 C589 488 560 493 549 485", track=track)
    scene.paint("wry smile", line((565, 480), (572, 495), "B95526", "E78F4F"),
                "548 487 C566 477 580 493 597 482 C600 480 603 483 600 487 "
                "C583 501 566 485 550 492 C546 494 545 490 548 487",
                "550 483 C564 491 585 485 596 475 C600 472 601 475 598 480 "
                "C588 491 567 498 551 489 C547 486 546 482 550 483", track=track)
