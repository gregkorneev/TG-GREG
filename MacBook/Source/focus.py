"""GREG scans a line, finishes typing, acknowledges the viewer and resumes."""
from portrait import face
from reader import earbud, frontal
from rig import UNIT, keys, line, pt

# Rotation is in the portrait's local space. At 7.5 degrees the face is upright.
# Reading leans follow the eyes. A brief lift clears the rim for the smile.
HEAD = [
    (0, 0, 8, 7.1), (15, -4, 5, 6.3), (28, 6, 8, 8.2),
    (39, 8, 13, 8.7), (53, -8, 5, 5.5), (66, -2, 10, 6.8),
    (78, 7, 7, 8.4), (83, 7, 12, 8.6), (99, -8, -12, 3.4),
    (109, -9, -7, 3.0), (117, -7, -11, 4.2), (133, -7, 14, 7.0),
    (141, -4, 6, 7.1), (157, 7, 11, 8.6), (170, 3, 6, 7.7), (180, 0, 8, 7.1),
]
# Frame, horizontal and vertical eye travel, relative height of the visible eye.
LOOK = [
    (0, -2, 3, 97), (9, -7, 3, 96), (18, 1, 4, 95),
    (26, 7, 4, 94), (34, 8, 4, 94), (39, -6, 5, 95),
    (50, -8, 4, 98), (57, -1, 5, 93), (63, -1, 5, 93),
    (70, 6, 4, 94), (80, 7, 5, 96), (87, 0, -3, 103),
    (101, 0, -1, 102), (116, 0, -1, 102), (125, -8, 5, 96),
    (137, -7, 4, 96), (146, 1, 4, 97), (155, 8, 3, 94),
    (165, 7, 4, 95), (173, -5, 4, 97), (180, -2, 3, 97),
]
BLINKS = ((36, 38, 43), (124, 125, 131))


def position(track, dx, dy):
    x, y, _ = track
    return [round(x + dx * UNIT, 2), round(y + dy * UNIT, 2), 0]


def gaze(scene, layers, side):
    left = side == "L"
    eye = layers["Eye " + side]
    transform = eye["ks"]
    anchor = transform["a"]["k"]
    drift = keys([(t, position(anchor, dx, dy)) for t, dx, dy, _ in LOOK])
    height = {t: h for t, _, _, h in LOOK}
    opacity = {0: 0, 180: 0}
    for start, end, opened in BLINKS:
        height = {t: h for t, h in height.items() if t < start-4 or t > opened}
        height.update({start-4: 95, start: .15, end: .15, opened: 96})
        opacity.update({start-3: 0, start: 100, end: 100, opened-1: 0})
    transform.update(p=drift, s=keys([(t, [100, h, 100]) for t, h in sorted(height.items())]))
    if left:
        lid = layers["Lid L"]
    else:
        p = scene.layer("Lid R", "Orbit R", (650.8, 419.5))
        p("crease", "F4A661", "620 425 C633 415 663 411 680 424 C665 415 641 417 620 425")
        p("lid", "402112", "621 421 C637 409 665 409 681 420 C685 424 681 427 677 426 C658 417 642 417 625 427 C620 427 618 424 621 421")
        lid = scene.current
    lid["ks"].update(p=drift, o=keys(sorted(opacity.items())))

    brow = layers["Brow " + side]["ks"]
    base = brow["p"]["k"]
    # The brow on the viewer's right lifts slightly earlier than its partner.
    lift = [(0, 0), (18, 2), (35, 5), (47, -1), (67, 4), (78, 3),
            (95 if left else 90, -7 if left else -13), (109, -6 if left else -10),
            (118, -4), (130, 4), (143, 0), (156, 2), (180, 0)]
    brow["p"] = keys([(t, position(base, 0, d)) for t, d in lift])
    brow["r"] = keys([(t, d if left else -d) for t, d in
                      [(0, 1), (34, 5), (51, -1), (75, 4), (97, -6),
                       (117, -3), (133, 4), (163, 0), (180, 1)]])

    # A cool, small reflected strip follows the eye and collapses with the lid.
    x, y = (488.5, 441) if left else (650.8, 419.5)
    p = scene.layer("Display reflection " + side, eye["nm"])
    p("window", line((x, y+11), (x, y+23), "9FCBFA", "416EAA"),
      [(x-14, y+13), (x-8, y+10, x+5, y+10, x+11, y+13),
       (x+10, y+17), (x+3, y+15, x-5, y+15, x-12, y+18)],
      alpha=[(0, 28), (36, 18), (47, 33), (82, 26), (97, 3), (117, 4),
             (134, 35), (160, 22), (180, 28)])


def portrait(scene):
    start = len(scene.parts)
    face(scene)
    parts = scene.parts[start:]
    frontal(parts)
    layers = {part["nm"]: part for part in parts}
    head = layers["Head"]
    del head["parent"]
    head["ks"].update(
        p=keys([(t, [*pt(610+x, 345+y), 0]) for t, x, y, _ in HEAD]),
        r=keys([(t, angle) for t, _, _, angle in HEAD]),
        s=keys([(t, [size, size, 100]) for t, size in
                [(0, 100), (39, 101), (56, 100.2), (82, 101.5), (101, 98.6),
                 (117, 98.9), (134, 101.5), (152, 100), (168, 100.4), (180, 100)]]))
    layers["Chestnut quiff"]["ks"]["r"] = keys([
        (0, 0), (29, -.35), (46, .33), (66, -.45), (86, .2), (102, .76),
        (117, -.2), (136, -.63), (148, .42), (164, -.15), (180, 0)])
    mouth = layers["Smile"]["ks"]
    # A relaxed mouth remains behind the lid, the grin rises into view on the glance.
    origin = mouth["p"]["k"]
    mouth["p"] = keys([(t, position(origin, 0, y)) for t, y in
                       [(0, 21), (83, 21), (100, 0), (117, 0), (131, 21), (180, 21)]])
    mouth["s"] = keys([(t, [w, h, 100]) for t, w, h in
                       [(0, 80, 48), (83, 80, 48), (101, 110, 106), (117, 109, 101),
                        (131, 80, 48), (180, 80, 48)]])
    for side in ("L", "R"):
        gaze(scene, layers, side)
        earbud(scene, side)
