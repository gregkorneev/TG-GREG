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
    frames = movie["op"]
    contacts, centers, sides = [], [], {}
    with ExitStack() as stack:
        def select(*names):
            player = stack.enter_context(isolate(movie, names))
            return lambda f, size=512: player.pixels(f, size)[:, :, 3] >= 128

        head = select("Head")
        sweater = select("Pullover", "White crew neck", "Polo collar")
        smile = select("Smile")
        for f in range(frames):
            face, chest, mouth = head(f), sweater(f), smile(f)
            contacts.append([(face & chest).sum(), (mouth & ~face).sum(), mouth.sum()])
            centers.append([v.mean() for v in np.nonzero(face)])
        for side in ("L", "R"):
            hand = select("Hand " + side)
            cuff = select("Forearm " + side)
            tear = select("Tear " + side)
            eye = select("Eye " + side)
            lid = select("Laugh lid " + side)
            wrist, blink, overlap = [], [], []
            for f in range(frames):
                wrist.append((hand(f) & cuff(f)).sum())
                blink.append((eye(f) | lid(f)).sum())
                overlap.append((tear(f) & eye(f)).sum())
            sides[side] = dict(wrist_min_px=int(min(wrist)), eye_min_px=int(min(blink)),
                               tear_eye_overlap_max_px=int(max(overlap)),
                               breath_eye_px=int(eye(106).sum()), breath_tear_px=int(tear(106).sum()),
                               poster_tear_32px=int(tear(0, 32).sum()))
        poster = {str(n): int(smile(0, n).sum()) for n in (20, 32, 100)}
    neck, outside, area = np.asarray(contacts).T
    speed = np.linalg.norm(np.diff(centers + centers[:1], axis=0), axis=1)
    return dict(sha256=sha256(raw).hexdigest(), frames=frames,
                neck_min_px=int(neck.min()), mouth_outside_max_px=int(outside.max()),
                mouth_open_px=int(area[0]), mouth_rest_px=int(area[106]),
                max_head_step=round(float(speed.max()), 2),
                seam_head_step=round(float(speed[-1]), 2), poster_smile_px=poster, sides=sides)
