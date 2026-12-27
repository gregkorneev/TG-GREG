"""Front view of the standing portrait, with a reading and handwriting performance."""
from portrait import face
from rig import UNIT, fixed, front, keys, line, mapped, oval, pt, sun

FRONT_FRAME = 54


def frontal(item):
    """Take the frontal key from each master curve before animating the close-up."""
    if isinstance(item, list):
        for child in item:
            frontal(child)
    elif isinstance(item, dict):
        if item.get("a") == 1 and "k" in item:
            track = item["k"]
            key = min(track, key=lambda k: abs(k["t"] - FRONT_FRAME))
            value = key["s"]
            item.update(fixed(value[0] if len(value) == 1 else value))
        else:
            for child in item.values():
                frontal(child)


# x and y offsets are in drawing units relative to the frontal head pivot.
HEAD = [
    (0, -3, -4, 6.4), (18, 4, -2, 8.6), (27, 1, 1, 8.0),
    (42, 3, -18, 8.3), (55, -6, -32, 5.6), (66, -8, -21, 4.2),
    (78, -13, -10, 4.9), (91, -4, -7, 6.3), (101, 0, -12, 6.1),
    (115, 9, -10, 8.1), (124, 11, -15, 8.9), (137, -6, -35, 6.3),
    (151, -5, -21, 5.8), (160, -6, -2, 5.6), (180, -3, -4, 6.4)
]
# Eyes lead the head at each change of focus.
LOOK = [(0, -6, 3), (12, 6, 2), (22, 9, 3), (28, -9, 6), (34, -4, 5),
        (41, 8, 3), (52, 3, 4), (62, -8, 7), (72, -11, 9), (83, -3, 10),
        (94, 1, 8), (99, -7, 10), (112, 3, 9), (120, 7, 7),
        (132, 0, -2), (141, 0, -2), (151, 3, 3), (157, -8, 4),
        (168, -10, 3), (180, -6, 3)]
BLINK = [(0, 96), (21, 96), (26, .2), (27, .2), (33, 97), (54, 102),
         (68, 93), (91, 91), (113, 94), (135, 101), (148, 99), (153, .2),
         (154, .2), (160, 97), (180, 96)]
LID = [(0, 0), (22, 0), (26, 100), (27, 100), (31, 0),
       (149, 0), (153, 100), (154, 100), (159, 0)]


def reader(s):
    p = s.layer("Collar")
    p("neck", "9D4B17", "554 450 668 450 669 519 554 519")
    p("shirt", "E3EAF1", "521 505 579 480 611 506 640 480 713 508")
    start = len(s.parts)
    face(s)
    portrait = s.parts[start:]
    frontal(portrait)
    layers = {part["nm"]: part for part in portrait}
    head = layers["Head"]
    del head["parent"]  # The tight crop ends at the screen, above the collar.
    head["ks"].update(
        p=keys([(t, [*pt(610+x, 345+y), 0]) for t, x, y, _ in HEAD]),
        r=keys([(t, angle) for t, _, _, angle in HEAD]),
        s=keys([(0, [100, 100, 100]), (26, [100.4, 99.6, 100]),
                (56, [99.1, 99.7, 100]), (88, [101.2, 100.6, 100]),
                (116, [101, 100.2, 100]), (137, [99.5, 100, 100]), (180, [100, 100, 100])]))
    layers["Chestnut quiff"]["ks"]["r"] = keys([
        (0, 0), (22, -.6), (39, .1), (59, .8), (78, -.5), (105, .2),
        (125, -.7), (142, .6), (162, -.2), (180, 0)])
    smile = layers["Smile"]["ks"]
    sx, sy, _ = smile["p"]["k"]
    smile["p"] = keys([(t, [sx, round(sy+dy*UNIT, 2), 0]) for t, dy in
                       [(0, 6), (27, 6), (48, 0), (136, 0), (161, 6), (180, 6)]])
    smile["s"] = keys([(0, [86, 70, 100]), (42, [90, 85, 100]),
        (79, [94, 87, 100]), (117, [98, 94, 100]), (138, [114, 109, 100]), (180, [86, 70, 100])])
    for side in ("L", "R"):
        gaze(s, layers, side)
        earbud(s, side)


def gaze(s, layers, side):
    left = side == "L"
    eye = layers["Eye " + side]["ks"]
    x, y, _ = eye["a"]["k"]
    # A small parallax of the glass eyes reads as a change of focus without adding sclera.
    gaze_track = keys([(t, [round(x+dx*UNIT, 2), round(y+dy*UNIT, 2), 0]) for t, dx, dy in LOOK])
    eye.update(p=gaze_track, s=keys([(t, [100, h, 100]) for t, h in BLINK]))
    if left:
        layers["Lid L"]["ks"].update(p=gaze_track, o=keys(LID))
    else:
        p = s.layer("Lid R", "Orbit R", (650.8, 419.5), opacity=LID)
        s.current["ks"]["p"] = gaze_track
        p("crease", "F4A661", "620 425 C633 415 663 411 680 424 C665 415 641 417 620 425")
        p("lid", "402112", "621 421 C637 409 665 409 681 420 C685 424 681 427 677 426 C658 417 642 417 625 427 C620 427 618 424 621 421")
    brow = layers["Brow " + side]["ks"]
    bx, by, _ = brow["p"]["k"]
    lift = [(0, 0), (23, 2), (42, -5 if left else -9), (57, -3), (73, 3),
            (90, 4 if left else 1), (116, 2), (134, -9 if left else -6), (154, 2), (180, 0)]
    brow["p"] = keys([(t, [bx, round(by+dy*UNIT, 2), 0]) for t, dy in lift])
    brow["r"] = keys([(0, 0), (42, -3), (80, 4 if left else -4),
                      (118, 1 if left else -2), (137, -3 if left else 3), (180, 0)])


def earbud(s, side):
    # Short inward-pointing stems, silicone tips and a vent on each outer shell.
    left = side == "L"

    def point(x, y):
        x = 414 + (x-410)*.69
        y = 420 + (y-420)*.71
        return front(x if left else 1220-x, y)

    def path(d):
        return mapped(d, point)

    p = s.layer("AirPods Pro " + side, "Head", point(408, 426))
    p("occlusion", "753713", path(oval(415, 425, 21, 22)), alpha=33)
    p("shell edge", "875D3D", path("407 399 C421 395 427 409 423 427 C421 436 418 437 420 444 L428 465 C431 476 414 481 409 471 L392 434 C386 417 391 403 407 399"))
    p("ceramic", line(point(392, 423), point(423, 414), "A7B6C9", "F9FEFF", "FFFFFF", "CFDCEA", "99AABC"),
      path("407 402 C417 398 425 410 420 427 C417 436 414 437 418 446 L425 465 C428 473 415 477 412 469 L395 432 C390 417 394 406 407 402"))
    p("dome", sun(point(401, 410), point(421, 433), "FFFFFF", "F7FCFF", "C4D2E1", "9CAEC5"),
      path("411 402 C429 406 422 438 410 438 C403 438 397 430 396 417 C395 409 402 402 411 402"))
    p("stem", line(point(405, 451), point(420, 446), "B3C5D7", "FFFFFF", "F3FDFF", "B3C1D3"),
      path("395 426 C399 433 405 432 413 432 L425 466 C427 470 415 474 412 468"))
    p("vent", "132031", path("398 413 C398 408 403 405 408 405 C412 405 413 409 410 411 L403 417 C400 419 398 417 398 413"))
    p("mesh", "445469", path("399 412 C402 407 406 406 409 407 L403 412"))
    p("sensor", "27374C", path(oval(416, 425, 2.5, 3.5)))
    p("contact", "8391A3", path("411 465 C416 467 421 464 424 461 L425 465 C422 469 417 471 413 469"))
    p("rim", "FFFFFF", path("394 418 C395 404 403 401 413 403 C403 401 397 413 394 418"))
