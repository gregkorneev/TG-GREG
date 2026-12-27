"""Shared portrait and Navy tailoring with a seated performance."""
import portrait as standing
from rig import fixed, keys, pt
from tailoring import jacket, lapels, neckwear, pocket


def place(layer, pivot, positions, rotations, scales):
    x, y = pivot
    layer["ks"].update(
        a=fixed([*pt(x, y), 0]),
        p=keys(positions, lambda p: [*pt(*p), 0]),
        r=keys(rotations),
        s=keys(scales, lambda p: [*p, 100]),
    )


def body(scene):
    # The lower edge stays seated. The upper body leans back as the hands pause.
    jacket(scene)
    layer = scene.current
    place(layer, (605, 720),
          [(0,(697,720)), (33,(695,721)), (66,(701,719)), (95,(702,721)),
           (116,(700,719)), (151,(695,721)), (180,(697,720))],
          [(0,0), (34,-1.1), (68,1.9), (83,1), (95,2), (116,1.1), (149,-.85), (180,0)],
          [(0,(106.5,101.5)), (35,(106,100)), (66,(107,103)),
           (98,(106,101)), (116,(106.5,102)), (148,(106,100)), (180,(106.5,101.5))])
    neckwear(scene)
    lapels(scene)
    pocket(scene)


# Time the original profile-to-front path keys to the pause between typing bursts.
TIMING = [(0,0), (12,35), (27,51), (54,73), (78,83), (91,95),
          (103,106), (113,115), (165,153), (180,180)]


def retime(prop):
    if isinstance(prop, list):
        for value in prop:
            retime(value)
    elif isinstance(prop, dict):
        if prop.get("a") == 1 and "k" in prop:
            for key in prop["k"]:
                frame = key["t"]
                for (f0, t0), (f1, t1) in zip(TIMING, TIMING[1:]):
                    if f0 <= frame <= f1:
                        key["t"] = round(t0 + (t1-t0) * (frame-f0) / (f1-f0))
                        break
        else:
            for item in prop.values():
                retime(item)


def portrait(scene):
    first = len(scene.parts)
    standing.face(scene)
    parts = {layer["nm"]: layer for layer in scene.parts[first:]}
    for layer in parts.values():
        retime(layer)
    head = parts["Head"]
    # Absolute neck motion keeps the chin over the collar during the turn.
    del head["parent"]
    place(head, (610,345),
          [(0,(694,337)), (9,(691,340)), (22,(695,335)), (34,(691,340)),
           (42,(685,346)), (65,(711,317)), (78,(706,325)), (84,(706,324)),
           (95,(717,332)), (111,(707,321)), (122,(704,323)), (148,(686,344)),
           (158,(694,334)), (169,(691,338)), (180,(694,337))],
          [(0,-3.4), (11,-4.5), (24,-3.1), (40,-6.3), (67,9.3), (79,7.5),
           (84,7.2), (95,14.7), (112,7.4), (122,7.5), (149,-5.1), (159,-2.4),
           (170,-3.8), (180,-3.4)],
          (104.8,105.1))

    # Both pupils look down at the display before the face turns up.
    for side in ("L","R"):
        eye = parts["Eye " + side]
        x, y, _ = eye["ks"]["a"]["k"]
        gaze = [(0,(-1.2,1.1)), (28,(-1.2,1.1)), (38,(-.4,.6)), (47,(0,0)),
                (119,(0,0)), (138,(-1.9,1.45)), (159,(-1,1.1)), (180,(-1.2,1.1))]
        eye["ks"]["p"] = keys(gaze, lambda d: [round(x+d[0],2),round(y+d[1],2),0])
    # The first short blink uses two lids. The longer wink uses just the far lid.
    lid = scene.layer("Lid R","Orbit R",(650.8,419.5),
                      opacity=[(0,0),(38,0),(42,100),(45,100),(49,0),(180,0)])
    lid("lid","402112","621 421 C634 405 665 407 680 420 C683 426 678 427 671 423 C657 418 643 417 628 425 C623 428 620 425 621 421")
