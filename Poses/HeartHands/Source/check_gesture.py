"""Measure contacts and the heart aperture in the final compressed animation."""

import gzip
import json
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256

import numpy as np
from base import NAME, ROOT
from framing import CAMERA
from render import Player


def isolate(movie, names):
    model = deepcopy(movie)
    for layer in model["layers"]:
        if layer["nm"] not in names:
            layer.pop("shapes", None)
            layer["ty"] = 3
    return Player(model)


def red_pixels(scene, heart, frame, size):
    """Count red pixels in the rendered heart, excluding the hands and shirt."""
    image = scene.pixels(frame, size).astype(int)
    visible = (image[:, :, 0] - image[:, :, 1] > 70) & (heart.pixels(frame, size)[:, :, 3] >= 128)
    return int(visible.sum())


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    contact, gaps, joints, areas, centers = [], [], [], [], []
    overlap = 0
    emoji = []
    # Measure the hand lift in the original composition, independent of the zoom.
    fixed_view = deepcopy(movie)
    camera = next(layer for layer in fixed_view["layers"] if layer["nm"] == CAMERA)
    camera["ks"]["s"] = {"a": 0, "k": [100, 100, 100]}
    framing = {}
    shoulders = []
    spans = []

    with ExitStack() as stack:
        scene = stack.enter_context(Player(raw))

        def see(*names):
            return stack.enter_context(isolate(movie, names))

        head = see("Head", "Ear far", "Ear near")
        heart = see("Ruby heart")
        torso = see("Cotton tee")
        lower = see("Black jeans", "Denim seams L", "Denim seams R", "Sneaker L", "Sneaker R")
        hair = see("Chestnut quiff")
        fixed_palms = [stack.enter_context(isolate(fixed_view, ["Palm " + side])) for side in ("L", "R")]
        arms = [(see("Sleeve " + side), see("Forearm " + side), see("Palm " + side)) for side in ("L", "R")]
        for t in range(movie["op"]):
            palms = []
            shirt = torso.pixels(t)[:, :, 3] >= 128
            for arm in arms:
                sleeve, forearm, palm = [part.pixels(t)[:, :, 3] >= 128 for part in arm]
                joints.append([int((sleeve & forearm).sum()), int((forearm & palm).sum())])
                shoulders.append(int((sleeve & shirt).sum()))
                palms.append(palm)
            left, right = palms
            if t in (0, 56, 179):
                centers.append([np.nonzero(p.pixels(t)[:, :, 3] >= 128)[0].mean() for p in fixed_palms])
            if t in (0, 74, 107, 179):
                hy, hx = np.nonzero(hair.pixels(t)[:, :, 3] >= 128)
                framing[str(t)] = {
                    "hair_width_px": int(hx.max() - hx.min() + 1),
                    "hair_top_px": int(hy.min()),
                    "shirt_bottom_px": int(np.nonzero(shirt)[0].max()),
                    "lower_body_px": int((lower.pixels(t)[:, :, 3] >= 128).sum()),
                }
            hands = left | right
            gaps.append(
                int(np.nonzero(hands)[0].min() - np.nonzero(head.pixels(t)[:, :, 3] >= 128)[0].max() - 1)
            )
            if 56 <= t <= 132:
                # Check the gesture in shirt space so the camera cannot hide hand growth.
                pair = [p.pixels(t)[:, :, 3] >= 128 for p in fixed_palms]
                spans.append(int(np.ptp(np.nonzero(pair[0] | pair[1])[1]) + 1))
                # Confirm both pairs of fingertips meet, even before the heart appears.
                join = left[:, 255] & right[:, 256]
                split = int(np.nonzero(hands)[0].mean())
                contact.append([int(join[:split].sum()), int(join[split:].sum())])
            shape = heart.pixels(t)[:, :, 3] >= 128
            areas.append(int(shape.sum()))
            if 74 <= t <= 107:
                emoji.append([red_pixels(scene, heart, t, size) for size in (20, 32)])
            overlap = max(overlap, int((shape & hands).sum()))
            if t in (33, 48, 56, 74, 89, 100, 107, 132, 144, 154):
                scene.still(t, 512).save(ROOT / "Tests" / f"TGS-{NAME}-{t:03d}.png")
        red = {str(size): red_pixels(scene, heart, 74, size) for size in (20, 32, 64, 100, 512)}
    centers = np.array(centers)
    report = {
        "sha256": sha256(raw).hexdigest(),
        "frames": movie["op"],
        "framing": framing,
        "min_shoulder_overlap_px": min(shoulders),
        "min_face_gap_px": min(gaps),
        "min_sleeve_overlap_px": min(x for x, y in joints),
        "min_wrist_overlap_px": min(y for x, y in joints),
        "joined_span_px": [min(spans), max(spans)],
        "min_index_contact_px": min(x for x, y in contact),
        "min_thumb_contact_px": min(y for x, y in contact),
        "lift_px": round(float((centers[0] - centers[1]).min()), 2),
        "seam_px": round(float(np.abs(centers[0] - centers[-1]).max()), 3),
        "max_heart_overlap_px": overlap,
        "red_pixels": red,
        "min_red_between_beats": dict(zip(("20", "32"), map(min, zip(*emoji)))),
        "heart_areas_px": [areas[t] for t in (60, 74, 89, 107, 130)],
    }
    print(report, flush=True)
    if any(areas[:61] + areas[130:]) or not areas[74] > areas[89] < areas[107]:
        raise ValueError("Check heart timing")
    if min(gaps) < 4 or min(map(min, contact)) < 2 or min(map(min, joints)) < 1 or overlap:
        raise ValueError("Check arm contact, face clearance and heart fit")
    return report
