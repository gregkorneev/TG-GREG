"""Proud tilt, one wink, a glance at the arm, then back to the viewer."""
from portrait import face
from reader import frontal
from rig import UNIT, keys, line, pt

# Frame, offset of the head, rotation. The unrolled front view is at 7.5°.
HEAD = [(0, -12, -6, 1), (14, -16, -9, -.5), (30, -12, 1, 3), (46, -13, -6, 1.5),
        (65, -9, -2, 3), (91, 1, 8, 11), (104, 3, 9, 12), (116, -2, 4, 8),
        (133, -18, -12, -1.5), (144, -14, -5, .8), (157, -10, -1, 2.8), (180, -12, -6, 1)]
LOOK = [(0, 0, 0), (56, 0, 0), (70, 11, 1), (86, 15, 6), (99, 14, 5),
        (109, 0, 1), (126, -2, -2), (141, 0, 0), (180, 0, 0)]


def portrait(s):
    start = len(s.parts)
    face(s)
    parts = s.parts[start:]
    frontal(parts)
    layers = {layer["nm"]: layer for layer in parts}
    head = layers["Head"]
    del head["parent"]
    head["ks"].update(p=keys([(t, [*pt(610+x, 345+y), 0]) for t, x, y, _ in HEAD]),
                      r=keys([(t, r) for t, _, _, r in HEAD]))
    layers["Chestnut quiff"]["ks"]["r"] = keys(
        [(0, 0), (18, -.55), (34, .62), (54, -.28), (95, .8),
         (115, .25), (137, -.95), (151, .3), (180, 0)])
    for side in ("L", "R"):
        left = side == "L"
        eye = layers["Eye " + side]["ks"]
        x, y, _ = eye["a"]["k"]
        eye["p"] = keys([(t, [round(x+dx*UNIT, 2), round(y+dy*UNIT, 2), 0]) for t, dx, dy in LOOK])
        wink = [(18, 102), (25, .15), (34, .15), (41, 104)] if left else [(29, 94)]
        eye["s"] = keys([(t, [100, h, 100]) for t, h in
                         [(0, 100), *wink, (53, 100), (99, 96), (105, .15), (107, .15),
                          (114, 102), (139, 96), (161, 101), (180, 100)]])
        if left:
            lid = layers["Lid L"]["ks"]
            close = [(20, 0), (25, 100), (34, 100), (39, 0)]
        else:
            p = s.layer("Lid R", "Orbit R", (650.8, 419.5))
            p("lid", "402112", "621 421 C637 409 665 409 681 420 C685 424 681 427 677 426 "
              "C658 417 642 417 625 427 C620 427 618 424 621 421")
            lid, close = s.current["ks"], []
        lid.update(p=eye["p"], o=keys([(0, 0), *close, (101, 0), (105, 100),
                                       (107, 100), (112, 0), (180, 0)]))
        brow = layers["Brow " + side]["ks"]
        bx, by, _ = brow["a"]["k"]
        arc = ([(0, 6, 9), (17, 6, 11), (29, 11, 14), (47, 4, 8), (95, -5, 1),
                (111, 4, 5), (131, 10, 13), (155, 4, 8), (180, 6, 9)] if left else
               [(0, -12, 3), (18, -10, 1), (28, -19, 6), (46, -11, 3), (94, -4, -6),
                (110, 3, -7), (131, 6, -12), (146, -8, 0), (161, -14, 5), (180, -12, 3)])
        brow["p"] = keys([(t, [bx, round(by+(v-9)*UNIT, 2), 0]) for t, v, _ in arc])
        brow["r"] = keys([(t, r) for t, _, r in arc])

    # Crooked grin on the effort, softening as the elbow drops.
    s.current = layers["Smile"]
    s.current["shapes"].clear()
    grin = [(0, 1), (44, 1), (86, 0), (111, 0), (136, 1), (180, 1)]
    s.paint("lip light", "FFDFB6",
            "548 490 C569 501 595 495 603 480 C595 500 565 506 548 490",
            "544 488 C570 508 605 489 610 465 C609 493 568 517 544 488", track=grin)
    s.paint("smirk", line((561, 478), (569, 495), "9F401F", "DE7639"),
            "547 484 C563 491 586 486 598 477 C603 473 607 478 603 483 "
            "C591 496 558 501 545 489 C541 485 543 482 547 484",
            "541 482 C562 496 592 483 603 465 C606 460 614 464 611 471 "
            "C601 495 559 509 537 488 C532 483 536 479 541 482", track=grin)
