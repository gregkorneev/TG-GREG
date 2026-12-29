"""Snow on Joy's nose. Frame zero is the hold just before the sneeze."""
import gzip
import json
from math import cos, pi, radians, sin
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "Standing/Source"))
from rig import CX, CY, END, UNIT, Scene, fixed, keys, mapped, oval

# Frame, head centre, tilt and squash. Both ears follow this pose before flopping.
POSES = [
    (0, 357, 163, -6, 69, 70), (9, 357, 165, -5, 69, 70),
    (22, 348, 143, -14, 68, 73), (26, 348, 142, -14, 68, 73),
    (34, 365, 210, 9, 73, 63), (38, 365, 207, 10, 71, 67),
    (49, 354, 155, -10, 68, 72), (58, 362, 170, 6, 70, 69),
    (67, 351, 160, -11, 69, 70), (78, 358, 163, 0, 69, 70),
    (93, 357, 166, -4, 69, 70), (112, 347, 154, -13, 69, 70),
    (133, 362, 151, 5, 69, 70), (151, 350, 160, -9, 69, 70),
    (169, 357, 163, -6, 69, 70), (END, 357, 163, -6, 69, 70),
]


def point(x, y):
    return CX + (x-256)/UNIT, CY + (y-256)/UNIT


def pivot(transform, x, y):
    transform.update(a=fixed([x, y]), p=fixed([x, y]))


def expression(head):
    blink = [(0, 100), (10, 100), (18, 21), (24, 25), (29, 0),
             (43, 0), (52, 100), (58, 65), (66, 100), (END, 100)]
    # Offset only the pupils and catchlights inside the eye sockets.
    for group in head["shapes"]:
        name = group["nm"]
        tr = group["it"][-1]
        if name in {"Glint", "Window", "Pupil", "Iris", "Lid", "Warm fur"}:
            left = group["it"][0]["ks"]["k"]["v"][0][0] < 150
            x, y = (105, 181) if left else (212, 183)
            pivot(tr, x, y)
            tr["s"] = keys(blink, lambda h: [100, h])
            if name in {"Glint", "Window", "Pupil"}:
                inward = 4 if left else -3
                gaze = [(0, inward, 3), (10, inward, 3), (18, 0, 0), (43, 0, 0),
                        (52, 3, 3), (74, 0, 1), (92, 0, 1), (104, -3, -3),
                        (129, 0, -3), (149, -3, -1), (168, inward, 3), (END, inward, 3)]
                tr["p"] = keys([(t, [x+dx, y+dy]) for t, dx, dy in gaze])
        elif name in {"Tongue", "Crease", "Smile"}:
            pivot(tr, 145, 249)
            tr["s"] = keys([(0, 100), (13, 10), (25, 10), (34, 140),
                            (47, 56), (62, 115), (86, 100), (END, 100)], lambda h: [100, h])

    lids = Scene({})
    paint = lids.layer("Squeeze")
    for x, y in ((105, 181), (212, 183)):
        paint("Closed eye", "362B33", mapped(
            "-22 3 C-12 -12 12 -12 22 3 C23 7 20 8 17 6 C6 -2 -6 -2 -17 6 C-20 8 -23 7 -22 3",
            lambda u, v: point(x+u, y+v)))
        lids.current["shapes"][0]["it"][-1]["o"] = keys([(23, 0), (29, 100), (43, 100), (49, 0)])
    head["shapes"][:0] = lids.current["shapes"]


def dog(layers):
    parts = {layer["nm"]: layer for layer in layers}
    for layer in layers:
        layer["op"] = END
    for name in ("Head", "Ears"):
        parts[name]["ks"].update(
            p=keys([(t, [x, y, 0]) for t, x, y, *_ in POSES]),
            r=keys([(t, angle) for t, _, _, angle, *_ in POSES]),
            s=keys([(t, [sx, sy, 100]) for t, _, _, _, sx, sy in POSES]))
    expression(parts["Head"])
    for group in parts["Ears"]["shapes"]:
        left = group["nm"] == "Folded ear"
        tr = group["it"][-1]
        pivot(tr, 98 if left else 255, 120)
        tr["r"] = keys([(0, 0), (22, 6), (33, -22), (41, 15), (51, -12), (60, 12),
                        (71, -6), (85, 0), (113, -7), (151, 3), (END, 0)],
                       lambda v: -v if left else v)
    tail = parts["Plume"]["ks"]
    pivot(tail, 96, 168)
    tail["r"] = keys([(0, 0), (13, -10), (25, -4), (35, 12), (47, -14),
                      (59, 5), (72, -13), (86, 3), (101, -12), (120, 0),
                      (138, -11), (156, 3), (170, -5), (END, 0)])
    # Foreshorten the plume as it swings behind the ears.
    tail["s"] = keys([(0, 96), (22, 90), (34, 80), (52, 88), (83, 96),
                      (113, 91), (135, 98), (155, 91), (END, 96)], lambda w: [w, 100, 100])
    # The sweater flexes from the hips while all four feet stay on the ground.
    for name in ("Pine wool", "Folded collar"):
        tr = parts[name]["ks"]
        pivot(tr, 140, 256)
        tr["r"] = keys([(0, 0), (22, -2), (35, 3), (48, -1), (59, 1), (77, 0),
                        (128, -1), (169, 0), (END, 0)])


def crystal(scene):
    # Use the same head keys until release to keep the flake attached to the nose.
    path = []
    for t, x, y, angle, sx, sy in POSES[:4]:
        a = radians(angle)
        dx, dy = -27*sx/100, 14*sy/100
        path.append((t, (round(x+dx*cos(a)-dy*sin(a), 2), round(y+dx*sin(a)+dy*cos(a), 2))))
    path.extend([(30, (337, 192)), (39, (438, 284)), (54, (476, 364)),
                 (95, (222, 31)), (114, (275, 53)), (133, (335, 74)),
                 (150, (337, 116)), (169, path[0][1]), (END, path[0][1])])
    paint = scene.layer("Snowflake", turn=[(0, 0), (26, -8), (54, 201), (95, -145),
                                           (133, -42), (150, -20), (169, 0)],
                        opacity=[(0, 100), (41, 100), (53, 0), (95, 0), (105, 100)])
    scene.current["ks"]["p"] = keys(path, lambda p: [*p, 0])
    # Preserve downward velocity across the intermediate flight samples.
    for key in scene.current["ks"]["p"]["k"]:
        if key["t"] in (30, 39, 95, 114, 133, 150):
            key.update(i=dict(x=.67, y=.67), o=dict(x=.33, y=.33))
    scene.current["ks"]["s"] = keys([(0, 74), (26, 74), (38, 114), (53, 18),
                                     (95, 20), (110, 112), (146, 94), (169, 74)],
                                    lambda s: [s, s, 100])
    arm = "-2 1 -2 -8 -9 -14 -6 -17 -2 -13 -2 -21 2 -21 2 -13 6 -17 9 -14 2 -8 2 1"
    for scale, color in ((1.08, "3384B5"), (1, "C6F7FF")):
        for angle in range(0, 360, 60):
            a = radians(angle)
            paint("Ice", color, mapped(arm, lambda x, y: point(
                scale*(x*cos(a)-y*sin(a)), scale*(x*sin(a)+y*cos(a)))))
            if scale > 1:
                stroke = dict(ty="st", c=fixed([.18, .49, .68, 1]), w=fixed(2.6),
                              o=fixed(100), lc=2, lj=2)
                scene.current["shapes"][0]["it"].insert(1, stroke)
    paint("Core", "FFFFFF", mapped(oval(0, 0, 4, 4), point))


def glints(scene):
    star = "0 -12 C2 -3 3 -2 10 0 C3 2 2 3 0 12 C-2 3 -3 2 -10 0 C-3 -2 -2 -3 0 -12"
    for i, (x, y, delay) in enumerate([(455, 194, 0), (472, 259, 3), (435, 310, 1),
                                        (388, 338, 5), (462, 352, 7)]):
        paint = scene.layer(f"Spark {i}", turn=[(31, -24), (63, 42)])
        start = 32 + delay
        scene.current["ks"]["p"] = keys([(start, [350, 228, 0]), (start+22, [x, y, 0])])
        scene.current["ks"]["s"] = keys([(start, 0), (start+10, 100), (start+23, 0)],
                                         lambda s: [s, s, 100])
        paint("Sparkle", "5EB8DD", mapped(star, point))
        paint("Light", "F1FFFF", mapped(star, lambda u, v: point(.62*u, .62*v)))


def snowfall(scene):
    # Stagger the peripheral flakes so the main crystal stays easy to follow.
    for i, (x, y, start, size) in enumerate([(47, 90, 117, 9), (454, 203, 155, 7),
                                           (198, 318, 123, 8), (213, 20, 157, 6),
                                           (466, 39, 40, 8), (35, 207, 10, 6)]):
        paint = scene.layer(f"Flurry {i}")
        tr = scene.current["ks"]
        timeline = []
        samples = {0, END, (start-1) % END}
        samples.update((start+offset) % END for offset in range(0, 111, 10))
        for t in sorted(samples):
            u = (t-start) % END
            # The repositioning happens at zero opacity.
            timeline.append((t, (round(x+10*sin(u/18), 2), round(y+.73*min(u, 110), 2),
                                 round(95*sin(min(u, 110)*pi/110)))))
        tr["p"] = keys([(t, [px, py, 0]) for t, (px, py, _) in timeline])
        tr["o"] = keys([(t, alpha) for t, (_, _, alpha) in timeline])
        tr["r"] = keys([(0, 0), (END, 120)])
        for angle in (0, 60, 120):
            a = radians(angle)
            paint("Snow", "A5DEFF", mapped(oval(0, 0, 1.7, size), lambda u, v: point(
                u*cos(a)-v*sin(a), u*sin(a)+v*cos(a))))
        paint("Frost", "FFFFFF", mapped(oval(0, 0, 2.6, 2.6), point))


def build():
    movie = json.loads((ROOT.parent / "JoyKnit/Design/JoyKnit.json").read_bytes())
    movie.update(nm=ROOT.name, op=END)
    dog(movie["layers"])
    snow = Scene({})
    snowfall(snow)
    glints(snow)
    crystal(snow)
    for layer in snow.parts:
        # Snow is drawn around its local origin, unlike the portrait layers.
        layer["ks"]["a"] = fixed([0, 0, 0])
        layer["ind"] += len(movie["layers"])
    movie["layers"][:0] = snow.parts[::-1]
    return json.dumps(movie, separators=(",", ":")).encode()


if __name__ == "__main__":
    raw = build()
    design = ROOT / "Design/JoySnow.json"
    if "--check" in sys.argv:
        if design.read_bytes() != raw:
            raise SystemExit("Rebuild JoySnow")
    else:
        design.write_bytes(raw)
        (ROOT / "JoySnow.tgs").write_bytes(gzip.compress(raw, mtime=0))
