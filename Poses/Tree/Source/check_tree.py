"""Check actual silhouettes in the compressed animation, including the loop seam."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

import numpy as np
from render import Player
from base import NAME, ROOT


def isolate(movie, names):
    # Null layers preserve every inherited transform in a partial render.
    layers = [layer if layer["nm"] in names else
              {**{k: v for k, v in layer.items() if k != "shapes"}, "ty": 3}
              for layer in movie["layers"]]
    return Player(dict(movie, layers=layers))


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    rows = ("crown", "middle", "lower")
    frames = movie["op"]
    contacts, centers = [], []
    with ExitStack() as stack:
        def select(*names):
            player = stack.enter_context(isolate(movie, names))
            return lambda f, size=512: player.pixels(f, size)[:, :, 3] >= 128

        hand = select("Left forearm")
        sleeve = select("Turning cuff")
        star = select("Gold star")
        tree = select("Crown", "Middle boughs", "Lower boughs")
        tube = select("Party popper")
        eyes = select("Eye L", "Eye R", "Lid L")
        foil = select(*(l["nm"] for l in movie["layers"] if l["nm"].startswith("Confetti Near")))
        lights = [select("Lights " + row) for row in rows]
        for f in range(frames):
            palm, gold = hand(f), star(f)
            centers.append([v.mean() for v in np.nonzero(palm)])
            contacts.append([(palm & gold).sum(), (tree(f) & gold).sum(),
                             (tube(f) & palm).sum(), (sleeve(f) & palm).sum(),
                             (eyes(f) & foil(f)).sum()])
        lit = [[f for f in range(frames) if mask(f, 128).any()] for mask in lights]
        if any(not fs for fs in lit):
            raise ValueError("A row of bulbs never lights up")
        poster = {"star": int(star(0, 32).sum()), "fir": int(tree(0, 32).sum())}

    grip, top, popper, wrist, occluded = np.asarray(contacts).T
    speed = np.linalg.norm(np.diff(centers + centers[:1], axis=0), axis=1)
    return dict(sha256=sha256(raw).hexdigest(), frames=frames,
                star_grip_min_px=int(min(grip[:36].min(), grip[157:].min())),
                star_seated_min_px=int(top[38:158].min()),
                star_released_max_px=int(grip[52:140].max()),
                popper_grip_min_px=int(popper[75:103].min()),
                wrist_min_px=int(wrist.min()), eye_overlap_max_px=int(occluded.max()),
                light_on=[fs[0] for fs in lit], light_off=[fs[-1]+1 for fs in lit],
                max_mitten_step=round(float(speed.max()), 2),
                seam_mitten_step=round(float(speed[-1]), 2), poster_32px=poster)
