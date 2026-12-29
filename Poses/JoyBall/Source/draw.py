"""Joy presses a rubber ball with his paw and follows the rebound."""
import gzip
import json
from pathlib import Path
import sys

from maltese import Maltese, SHADE, coat, point
from rig import fixed, keys, mapped, oval, sun

ROOT = Path(__file__).resolve().parents[1]


def leg(scene, x, y, far=False):
    scene.layer("Paw " + str(x))

    def local(name, color, path, width=0):
        scene.shape(name, color, mapped(path, lambda a, b: (x+a, y+b)), width)

    local("Leg", "C4C5D2" if far else coat(y-99, y),
          "-36 -131 C-42 -97 -24 -68 -26 -42 -32 -45 -29 -32 "
          "C-52 -14 -39 2 -22 0 C-6 4 28 2 28 -13 "
          "C31 -36 21 -61 35 -79 30 -79 C52 -115 45 -146 28 -156", 4)
    local("Toes", "9999AD" if far else "BEBFCE",
          "-23 0 C-29 -7 -24 -17 -17 -17 C-23 -12 -21 -4 -18 0")
    local("Toes", "9999AD" if far else "BEBFCE",
          "-6 1 C-10 -8 -6 -13 0 -15 C-4 -11 -4 -5 0 1")


def model():
    scene = Maltese({"name": ROOT.name})
    shape = scene.shape
    scene.layer("Plume")
    shape("Curl", coat(119, 238),
          "381 243 C429 209 465 141 394 148 C372 149 357 165 348 187 "
          "C338 167 345 149 358 138 343 144 C366 89 462 91 471 169 "
          "477 158 C492 213 453 251 418 269", 4)
    shape("Silk", SHADE, "413 231 C453 199 459 145 407 134 C467 136 471 201 413 231")
    leg(scene, 331, 405, True)
    leg(scene, 150, 444, True)
    scene.layer("Body")
    shape("Back", coat(195, 371),
          "123 233 C192 159 316 218 381 207 C443 199 463 265 439 313 "
          "C415 361 351 332 293 356 302 359 C252 381 228 368 202 380 "
          "C121 393 83 305 123 233", 4)
    leg(scene, 397, 429)
    scene.layer("Haunch")
    shape("Rump", coat(330, 429), "346 252 C367 200 436 203 444 258 C451 290 429 336 418 359 371 357 C365 320 329 320 346 252")
    shape("Knee", SHADE, "349 261 C320 320 380 316 371 373 C395 324 342 319 349 261")
    shape("Waves", "EBE9ED", "282 294 C315 307 332 275 333 262 C337 290 323 302 309 306 321 306 C304 324 282 310 270 301 296 306")
    leg(scene, 241, 460)
    scene.layer("Bib")
    shape("Chest", coat(330, 460), "112 246 C99 280 99 319 124 346 121 333 C146 382 182 374 201 389 199 378 C238 391 283 340 294 281 289 249")
    shape("Ruff", SHADE, "123 286 C164 312 245 302 290 248 C280 306 209 345 171 335 184 331 C150 328 132 310 123 286")
    scene.head(pivot=point(174, 186), turn=6)
    return scene


def animate(scene, name, pivot, positions, angles=0, scales=(100, 100)):
    layer = next(part for part in scene.parts if part["nm"] == name)
    layer["ks"].update(a=fixed([*pivot, 0]), p=keys(positions, lambda p: [*p, 0]),
                       r=keys(angles), s=keys(scales, lambda s: [*s, 100]))


def dog(scene):
    animate(scene, "Plume", (407, 226), (407, 226),
            [(t, -10 if t % 20 else 7) for t in range(0, 181, 10)])
    bow = [(0, 0), (20, 15), (38, 64), (48, 70), (68, -13),
           (89, 30), (103, 7), (117, 25), (132, 18), (155, 0), (180, 0)]
    animate(scene, "Body", (390, 273), (390, 273), [(t, -d/10) for t, d in bow])
    animate(scene, "Bib", (195, 315), [(t, (195, 305-d*.24)) for t, d in bow])
    animate(scene, "Head", (174, 186), [(t, (174+d*.28, 186+d*.72)) for t, d in bow],
            [(0, 6), (36, -9), (48, -8), (68, 4), (90, -5), (130, 0), (160, 6), (180, 6)])
    head = next(layer for layer in scene.parts if layer["nm"] == "Head")
    for group in head["shapes"]:
        if group["nm"] in {"Pupil", "Window", "Glint"}:
            group["it"][-1]["p"] = keys([(0, [0, 1]), (30, [1, 5]), (48, [1, 5]),
                                         (70, [-2, 3]), (88, [-2, 5]), (126, [0, 5]),
                                         (160, [0, 1]), (180, [0, 1])])
    # Keep the shoulder inside the ruff as the wrist swings across the ball.
    animate(scene, "Paw 241", (241, 326),
            [(0, (241, 326)), (14, (243, 319)), (28, (230, 324)),
             (39, (220, 332)), (48, (226, 343)), (59, (255, 304)),
             (80, (250, 316)), (94, (241, 326)), (180, (241, 326))],
            [(0, 0), (14, -6), (28, 29), (39, 25), (48, 23), (59, -14), (94, 0)],
            [(0, (100, 100)), (28, (103, 49)), (39, (110, 62)), (48, (111, 67)),
             (59, (102, 69)), (94, (100, 100))])


def ball(scene):
    shape = scene.shape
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
    animate(scene, "Red rubber", (180, 435), track,
            [(0, 0), (48, 0), (88, -90), (112, -10), (126, -5), (139, 0)],
            [(0, normal), (38, normal), (48, (119, 68)), (54, (95, 106)), (62, normal),
             (85, normal), (88, (91, 110)), (92, normal), (110, normal),
             (112, (105, 95)), (116, normal)])

    # Use linear interpolation between samples to retain speed at impact.
    for key in scene.current["ks"]["p"]["k"]:
        if 52 <= key["t"] < 126:
            key.update(i=dict(x=.67, y=.67), o=dict(x=.33, y=.33))


def build():
    scene = model()
    dog(scene)
    ball(scene)
    movie = scene.movie()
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
