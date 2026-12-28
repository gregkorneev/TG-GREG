"""Verify the face, earphones and stationary enclosure in rendered TGS frames."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

import numpy as np
from render import Player
from base import NAME, ROOT


def isolate(movie, names):
    # Keep parent transforms active even when only one feature is visible.
    layers = []
    for layer in movie["layers"]:
        item = layer.copy()
        if item["nm"] not in names:
            item.pop("shapes", None)
            item["ty"] = 3
        layers.append(item)
    return Player(dict(movie, layers=layers))


def mask(player, t, size=512):
    return player.pixels(t, size)[:, :, 3] >= 128


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    gaps, smile, contact, overlap = [], [], [], []
    poster = {}
    with ExitStack() as stack:
        def see(*names):
            return stack.enter_context(isolate(movie, names))

        shell = see("MacBook base", "MacBook lid")
        apple = see("Apple inlay")
        face = see("Head")
        eyes = see("Eye L", "Eye R", "Lid L", "Lid R")
        mouth = see("Smile")
        pods = see("AirPods Pro L", "AirPods Pro R")
        ears = see("Ear far", "Ear near")
        scene = stack.enter_context(Player(raw))
        hardware = mask(shell, 0)
        rim = int(np.nonzero(hardware)[0].min())
        inlay = mask(apple, 0)
        for t in range(movie["op"]):
            if not np.array_equal(hardware, mask(shell, t)) or not np.array_equal(inlay, mask(apple, t)):
                raise ValueError("The MacBook and its inlay should stay still")
            feature = mask(eyes, t) | mask(pods, t)
            gaps.append(rim - int(np.nonzero(feature)[0].max()) - 1)
            smile.append(int((mask(mouth, t) & ~hardware).sum()))
            overlap.append(int(np.nonzero(mask(face, t))[0].max()) - rim)
            for pod, ear in zip(np.hsplit(mask(pods, t), 2), np.hsplit(mask(ears, t), 2)):
                contact.append(float((pod & ear).sum() / pod.sum()))
            if t in (38, 83, 99, 114, 135):
                scene.still(t, 512).save(ROOT / "Tests" / f"TGS-{NAME}-{t:03d}.png")
        for n in (20, 32, 64, 100):
            visible = mask(eyes, 0, n) & ~mask(shell, 0, n)
            poster[str(n)] = dict(eye_pixels=[int(eye.sum()) for eye in np.hsplit(visible, 2)],
                                   inlay_pixels=int(mask(apple, 0, n).sum()))
    return dict(sha256=sha256(raw).hexdigest(), frames=movie["op"], rigid_shell=True,
                min_eye_or_pod_gap_px=min(gaps), min_chin_overlap_px=min(overlap),
                min_pod_in_ear=round(min(contact), 4), poster=poster,
                smile_pixels={str(t): smile[t] for t in (0, 66, 99, 114, 145, 179)})
