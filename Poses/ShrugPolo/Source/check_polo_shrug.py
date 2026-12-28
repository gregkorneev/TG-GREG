"""Measure the short sleeves, exposed arms and hand motion in the final TGS."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

import numpy as np

from base import NAME, ROOT
from clearance import isolate, mask, motion_stats


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    report = dict(sha256=sha256(raw).hexdigest(), frames=movie["op"], arms={})
    with ExitStack() as stack:
        def see(*names):
            return stack.enter_context(isolate(movie, names))

        head = see("Head", "Ear near", "Ear far")
        body = see("Polo")
        buttons = see("Polo buttons")
        hands = see("Palm L", "Thumb L", "Palm R", "Thumb R")
        caps = see("Shoulder L", "Shoulder R")
        arms = see("Forearm L", "Forearm R")
        samples = {"L": [], "R": []}
        shirts = []
        for frame in range(movie["op"]):
            face = mask(head, frame)
            shirt = mask(body, frame)
            palms = mask(hands, frame)
            sleeves = mask(caps, frame)
            skin = mask(arms, frame)
            shirts.append((shirt[370].sum(), shirt[444].sum(),
                           (mask(buttons, frame) & ~face & ~sleeves).sum()))
            for axis in (0, 1):
                face = np.logical_or.reduce([np.roll(face, d, axis) for d in range(-4, 5)])
            for side, region in (("L", slice(None, 256)), ("R", slice(256, None))):
                palm = palms[:, region]
                sleeve = sleeves[:, region]
                arm = skin[:, region]
                y, x = np.nonzero(palm)
                inward = x.mean() if side == "L" else palm.shape[1] - 1 - x.mean()
                samples[side].append((inward, y.mean(), np.nonzero(sleeve)[0].min(),
                                      (palm & face[:, region]).sum(), (arm & palm).sum(),
                                      (arm & sleeve).sum(), (sleeve & shirt[:, region]).sum()))
        chest, waist, visible = np.array(shirts).T
        report["polo"] = dict(min_chest_px=int(chest.min()), max_waist_px=int(waist.max()),
                              min_buttons_px=int(visible.min()))
        for side, data in samples.items():
            x, y, top, overlap, wrist, hem, shoulder = np.array(data).T
            report["arms"][side] = dict(
                hand_rise_px=round(float(y[90] - y[0]), 2),
                shoulder_rise_px=int(top[90] - top[0]),
                **motion_stats(x, y, top),
                min_wrist_px=int(wrist.min()), min_sleeve_px=int(hem.min()),
                min_shoulder_px=int(shoulder.min()), max_buffer_overlap_px=int(overlap.max()),
                poster_pixels={str(n): int(np.hsplit(mask(hands, 0, n), 2)[0 if side == "L" else 1].sum())
                               for n in (20, 32, 64, 100)})
    return report
