"""Joy presses a rubber ball with his paw and follows the rebound."""
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "JoyStanding/Source"))
from draw import scene, shape, oval, point
from rig import keys, sun, fixed


def animate(name, pivot, positions, angles=0, scales=(100, 100)):
    layer = next(part for part in scene.parts if part["nm"] == name)
    layer["ks"].update(a=fixed([*pivot, 0]), p=keys(positions, lambda p: [*p, 0]),
                       r=keys(angles), s=keys(scales, lambda s: [*s, 100]))


def dog():
    animate("Plume", (407, 226), (407, 226),
            [(t, -10 if t % 20 else 7) for t in range(0, 181, 10)])
    bow = [(0, 0), (20, 15), (38, 64), (48, 70), (68, -13),
           (89, 30), (103, 7), (117, 25), (132, 18), (155, 0), (180, 0)]
    animate("Body", (390, 273), (390, 273), [(t, -d/10) for t, d in bow])
    animate("Bib", (195, 315), [(t, (195, 305-d*.24)) for t, d in bow])
    animate("Head", (174, 186), [(t, (174+d*.28, 186+d*.72)) for t, d in bow],
            [(0, 6), (36, -9), (48, -8), (68, 4), (90, -5), (130, 0), (160, 6), (180, 6)])
    head = next(layer for layer in scene.parts if layer["nm"] == "Head")
    for group in head["shapes"]:
        if group["nm"] in {"Pupil", "Window", "Glint"}:
            group["it"][-1]["p"] = keys([(0, [0, 1]), (30, [1, 5]), (48, [1, 5]),
                                         (70, [-2, 3]), (88, [-2, 5]), (126, [0, 5]),
                                         (160, [0, 1]), (180, [0, 1])])
    # Keep the shoulder inside the ruff as the wrist swings across the ball.
    animate("Paw 241", (241, 326),
            [(0, (241, 326)), (14, (243, 319)), (28, (230, 324)),
             (39, (220, 332)), (48, (226, 343)), (59, (255, 304)),
             (80, (250, 316)), (94, (241, 326)), (180, (241, 326))],
            [(0, 0), (14, -6), (28, 29), (39, 25), (48, 23), (59, -14), (94, 0)],
            [(0, (100, 100)), (28, (103, 49)), (39, (110, 62)), (48, (111, 67)),
             (59, (102, 69)), (94, (100, 100))])


def ball():
    scene.layer("Red rubber")
    shape("Ball", sun(point(163, 412), point(223, 463), "FF4752", "E70D31", "980623"),
          oval(180, 435, 44, 44), 3)
    for row in range(-2, 3):
        for col in range(-2, 3):
            dx, dy = col*15 + (row % 2)*7, row*15
            if dx*dx + dy*dy > 39**2:
                continue
            x, y = 180+dx, 435+dy
            shape("Dimple", "B1072B", oval(x, y, 4, 4))
            shape("Stud", "F92940", oval(x, y-1, 3.6, 3.4))
            shape("Glint", "FF8B89", oval(x-1, y-2, 1.6, 1))
    # Flight segments use constant acceleration, with shorter rebounds.
    track = [(0, (180, 435)), (38, (180, 435)), (48, (180, 449)), (52, (176, 435))]
    arcs = [(52, 88, 110, 176, 135), (88, 112, 52, 135, 162), (112, 126, 16, 162, 176)]
    # Lower the centre by the lost radius on each compressed landing.
    compression = {88: 4, 112: 2}
    for start, end, height, left, right in arcs:
        for t in range(start+2, end+1, 2):
            u = (t-start)/(end-start)
            y = 435 - 4*height*u*(1-u) + compression.get(t, 0)
            track.append((t, (round(left+(right-left)*u, 2), round(y, 2))))
    track.extend([(139, (180, 435)), (180, (180, 435))])
    normal = (100, 100)
    animate("Red rubber", (180, 435), track,
            [(0, 0), (48, 0), (88, -90), (112, -10), (126, -5), (139, 0)],
            [(0, normal), (38, normal), (48, (119, 68)), (54, (95, 106)), (62, normal),
             (85, normal), (88, (91, 110)), (92, normal), (110, normal),
             (112, (105, 95)), (116, normal)])

    # Use linear interpolation between samples to retain speed at impact.
    for key in scene.current["ks"]["p"]["k"]:
        if 52 <= key["t"] < 126:
            key.update(i=dict(x=.67, y=.67), o=dict(x=.33, y=.33))


def build():
    dog()
    ball()
    movie = scene.movie()
    movie["nm"] = ROOT.name
    raw = json.dumps(movie, separators=(",", ":")).encode()
    design = ROOT / "Design/JoyBall.json"
    if "--check" in sys.argv:
        if design.read_bytes() != raw:
            raise SystemExit("Rebuild JoyBall")
        return
    design.write_bytes(raw)
    (ROOT / "JoyBall.tgs").write_bytes(gzip.compress(raw, mtime=0))


if __name__ == "__main__":
    build()
