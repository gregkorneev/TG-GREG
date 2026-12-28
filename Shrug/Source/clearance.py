"""Measure the silhouette, wrists and reading size using the final vector file."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

import numpy as np
from render import Player
from base import NAME, ROOT


def isolate(movie, names):
    # Use nulls outside the selection to retain the full transform hierarchy.
    layers = [layer if layer["nm"] in names else
              {**{k: v for k, v in layer.items() if k != "shapes"}, "ty": 3}
              for layer in movie["layers"]]
    return Player(dict(movie, layers=layers))


def mask(player, frame, size=512):
    return player.pixels(frame, size)[:, :, 3] >= 128


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    report = dict(sha256=sha256(raw).hexdigest(), frames=movie["op"], arms={})
    with ExitStack() as stack:
        def see(*names):
            return stack.enter_context(isolate(movie, names))

        face = see("Head", "Ear near", "Ear far")
        hands = see("Palm L", "Thumb L", "Palm R", "Thumb R")
        cuffs = see("Cuff L", "Cuff R")
        shoulders = see("Shoulder L", "Shoulder R")
        samples = {"L": [], "R": []}
        for frame in range(movie["op"]):
            head = mask(face, frame)
            # Require four clear pixels even at the maximum reach.
            padded = head
            for axis in (0, 1):
                padded = np.logical_or.reduce([np.roll(padded, d, axis) for d in range(-4, 5)])
            palms = mask(hands, frame)
            sleeves = mask(shoulders, frame)
            joint = palms & mask(cuffs, frame)
            for side, region in (("L", slice(None, 256)), ("R", slice(256, None))):
                hand = palms[:, region]
                y = np.nonzero(hand)[0]
                top = np.nonzero(sleeves[:, region])[0].min()
                overlap = np.count_nonzero(padded[:, region] & hand)
                contact = np.count_nonzero(joint[:, region])
                samples[side].append((float(y.mean()), int(top), int(overlap), int(contact)))
        for side, data in samples.items():
            center, top, overlap, contact = np.array(data).T
            poster = {}
            for n in (20, 32, 64, 100):
                split = np.hsplit(mask(hands, 0, n), 2)
                poster[str(n)] = int(split[0 if side == "L" else 1].sum())
            report["arms"][side] = dict(
                hand_rise_px=round(float(center[90] - center[0]), 2),
                shoulder_rise_px=int(top[90] - top[0]),
                highest_frame=int(center.argmin()),
                max_buffer_overlap_px=int(overlap.max()),
                min_cuff_overlap_px=int(contact.min()),
                poster_pixels=poster)
    for arm in report["arms"].values():
        if arm["max_buffer_overlap_px"] or arm["min_cuff_overlap_px"] < 100:
            raise ValueError("Check the thumb clearance and cuff contact")
    return report
