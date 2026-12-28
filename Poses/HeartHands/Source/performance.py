"""The master portrait in front view, with a soft, bilateral blink."""

from portrait import face
from reader import frontal
from rig import fixed, keys, line, oval, sun

# The frontal drawing in portrait.py is unrolled by 7.5 degrees.
# Frame, centre of the skull, rotation in composition space.
HEAD = [
    (0, 256, 112, 7.5),
    (13, 256, 114, 8),
    (42, 255, 111, 7),
    (63, 253, 112, 5),
    (87, 248, 113, -0.5),
    (102, 247, 114, -1),
    (119, 249, 113, 0.2),
    (135, 251, 112, 2),
    (159, 256, 114, 8.4),
    (180, 256, 112, 7.5),
]
OPENING = [(0, 100), (44, 102), (80, 96), (97, 94), (103, 0.2), (107, 0.2), (115, 96), (139, 98), (180, 100)]
LIDS = [(0, 0), (99, 0), (103, 100), (107, 100), (112, 0), (180, 0)]


def portrait(scene):
    start = len(scene.parts)
    face(scene)
    parts = scene.parts[start:]
    frontal(parts)
    layers = {part["nm"]: part for part in parts}
    head = layers["Head"]
    head["parent"] = "Orbit breath"
    head["ks"].update(
        p=keys([(t, [x, y, 0]) for t, x, y, _ in HEAD]),
        s=fixed([48, 48, 100]),
        r=keys([(t, r) for t, _, _, r in HEAD]),
    )
    layers["Chestnut quiff"]["ks"]["r"] = keys(
        [(0, 0), (23, 0.4), (53, -0.4), (87, 0.65), (108, -0.4), (157, 0.5), (180, 0)]
    )
    p = scene.layer("Lid R", "Orbit R", (650.8, 419.5), opacity=LIDS)
    p("crease", "F4A661", "620 425 C633 415 663 411 680 424 C665 415 641 417 620 425")
    p(
        "lid",
        "402112",
        "621 421 C637 409 665 409 681 420 C685 424 681 427 677 426 "
        "C658 417 642 417 625 427 C620 427 618 424 621 421",
    )
    layers["Lid L"]["ks"]["o"] = keys(LIDS)
    for side, sign in (("L", -1), ("R", 1)):
        layers["Eye " + side]["ks"]["s"] = keys(OPENING, lambda h: [100, h, 100])
        brow = layers["Brow " + side]["ks"]
        x, y, _ = brow["a"]["k"]
        brow["p"] = keys(
            [
                (t, [x, y + dy, 0])
                for t, dy in [(0, -3), (38, -7), (66, -5), (103, 1), (120, -6), (160, -2), (180, -3)]
            ]
        )
        brow["r"] = keys([(t, sign * a) for t, a in [(0, 3), (56, 6), (99, 9), (135, 6), (180, 3)]])
    # A slight tint under each eye follows the cheek lift.
    cheek = scene.layer("Cheeks", "Head", opacity=[(0, 0), (45, 0), (86, 32), (112, 37), (158, 0), (180, 0)])
    for x, y in ((494, 484), (738, 452)):
        cheek("flush", sun((x, y), (x + 37, y), "F47A60", "FFAB78", "FFCA91"), oval(x, y, 37, 16))
    scene.parts.insert(scene.parts.index(layers["Orbit L"]), scene.parts.pop())
    mouth = layers["Smile"]
    mouth["shapes"].clear()
    scene.current = mouth
    curve = [(0, 0), (35, 0), (85, 1), (119, 1), (170, 0), (180, 0)]
    scene.paint(
        "lip light",
        "FFE3BA",
        "556 491 C568 494 581 492 590 487 C582 496 569 498 556 491",
        "547 490 C566 501 590 494 602 480 C592 498 569 507 547 490",
        track=curve,
    )
    scene.paint(
        "smile",
        line((572, 480), (574, 496), "AC4D25", "E78949"),
        "554 486 C564 490 582 488 591 482 C595 480 597 484 594 487 "
        "C584 494 564 496 553 491 C550 489 550 485 554 486",
        "545 482 C562 494 584 490 599 475 C603 472 606 476 603 481 "
        "C590 498 560 502 542 487 C539 484 541 480 545 482",
        track=curve,
    )
