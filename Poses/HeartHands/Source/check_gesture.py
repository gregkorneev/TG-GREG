"""Measure contacts and the heart aperture in the final compressed animation."""

import gzip
import json
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256

import numpy as np
from base import NAME, ROOT
from render import Player


def isolate(movie, names):
    model = deepcopy(movie)
    for layer in model["layers"]:
        if layer["nm"] not in names:
            layer.pop("shapes", None)
            layer["ty"] = 3
    return Player(model)


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    contact, gaps, joints, areas, centers = [], [], [], [], []
    overlap = 0
    red = {}
    with ExitStack() as stack:
        scene = stack.enter_context(Player(raw))

        def see(*names):
            return stack.enter_context(isolate(movie, names))

        head = see("Head", "Ear far", "Ear near")
        heart = see("Ruby heart")
        arms = [(see("Sleeve " + side), see("Forearm " + side), see("Palm " + side)) for side in ("L", "R")]
        for t in range(movie["op"]):
            palms = []
            for arm in arms:
                sleeve, forearm, palm = [part.pixels(t)[:, :, 3] >= 128 for part in arm]
                joints.append([int((sleeve & forearm).sum()), int((forearm & palm).sum())])
                palms.append(palm)
            left, right = palms
            centers.append([np.nonzero(palm)[0].mean() for palm in palms])
            hands = left | right
            gaps.append(
                int(np.nonzero(hands)[0].min() - np.nonzero(head.pixels(t)[:, :, 3] >= 128)[0].max() - 1)
            )
            if 56 <= t <= 132:
                # Confirm both pairs of fingertips meet, even before the heart appears.
                join = left[:, 255] & right[:, 256]
                contact.append([int(join[:242].sum()), int(join[242:].sum())])
            shape = heart.pixels(t)[:, :, 3] >= 128
            areas.append(int(shape.sum()))
            overlap = max(overlap, int((shape & hands).sum()))
            if t in (33, 56, 74, 107, 132, 154):
                scene.still(t, 512).save(ROOT / "Tests" / f"TGS-{NAME}-{t:03d}.png")
        for size in (32, 64, 100, 512):
            image = scene.pixels(74, size).astype(int)
            visible = (image[:, :, 0] - image[:, :, 1] > 70) & (heart.pixels(74, size)[:, :, 3] >= 128)
            red[str(size)] = int(visible.sum())
    centers = np.array(centers)
    report = {
        "sha256": sha256(raw).hexdigest(),
        "frames": movie["op"],
        "min_face_gap_px": min(gaps),
        "min_sleeve_overlap_px": min(x for x, y in joints),
        "min_wrist_overlap_px": min(y for x, y in joints),
        "min_index_contact_px": min(x for x, y in contact),
        "min_thumb_contact_px": min(y for x, y in contact),
        "lift_px": round(float((centers[0] - centers[74]).min()), 2),
        "seam_px": round(float(np.abs(centers[0] - centers[-1]).max()), 3),
        "max_heart_overlap_px": overlap,
        "red_pixels": red,
        "heart_areas_px": [areas[t] for t in (60, 74, 89, 107, 130)],
    }
    print(report, flush=True)
    if any(areas[:61] + areas[130:]) or not areas[74] > areas[89] < areas[107]:
        raise ValueError("Check heart timing")
    if min(gaps) < 4 or min(map(min, contact)) < 2 or min(map(min, joints)) < 1 or overlap:
        raise ValueError("Check arm contact, face clearance and heart fit")
    return report
