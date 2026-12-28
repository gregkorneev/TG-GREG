"""Measure the rendered joints, silhouette clearance and travel, including the seam."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

import numpy as np

from base import NAME, ROOT
from check_laugh import isolate


def check_gaze(movie):
    """Remove head motion and compare open eyes against their first frame."""
    layers = []
    for layer in movie["layers"]:
        if layer["nm"] == "Head":
            ks = layer["ks"]
            layer = dict(layer, ks=dict(ks, p=ks["a"], r={"a": 0, "k": 0}))
        layers.append(layer)
    steady = dict(movie, layers=layers)
    results = {}
    for side in ("L", "R"):
        changes = []
        with isolate(steady, ["Eye " + side, "Lid " + side]) as player:
            reference = player.pixels(0, 512)[:, :, 3].copy()
            for f in range(movie["op"]):
                if 99 < f < 114 or (side == "L" and 18 < f < 41):
                    continue
                alpha = player.pixels(f, 512)[:, :, 3]
                changes.append(int(np.count_nonzero(alpha != reference)))
        results[side] = {"open_frames": len(changes), "max_changed_pixels": max(changes)}
    return results


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    frames = movie["op"]
    contacts, clearance, centers, ratios = [], [], [], []
    with ExitStack() as stack:
        def select(*names):
            player = stack.enter_context(isolate(movie, names))
            return lambda f, size=512: player.pixels(f, size)[:, :, 3] >= 128

        portrait = select("Head", "Ear near", "Ear far", "Chestnut quiff", "Hair undershave")
        chest = select("Polo", "Polo collar")
        arms = {side: (select("Fist " + side), select("Forearm " + side),
                       select("Biceps " + side), select("Shoulder " + side, "Sleeve band " + side))
                for side in ("L", "R")}
        small = int(arms["R"][0](0, 32).sum())
        for f in range(frames):
            head, shirt = portrait(f), chest(f)
            overlap = {"neck": int((head & shirt).sum())}
            areas = {}
            for side, parts in arms.items():
                hand, lower, upper, sleeve = [part(f) for part in parts]
                overlap["wrist_" + side] = int((hand & lower).sum())
                overlap["elbow_" + side] = int((lower & upper).sum())
                overlap["sleeve_" + side] = int((upper & sleeve).sum())
                overlap["shoulder_" + side] = int((sleeve & shirt).sum())
                if side == "L":
                    overlap["hip"] = int((hand & shirt).sum())
                else:
                    raised = hand
                areas[side] = np.array([hand.sum(), lower.sum(), (hand | lower | upper | sleeve).sum()])
            ratios.append(areas["R"] / areas["L"])
            contacts.append(overlap)
            y, x = np.nonzero(raised)
            centers.append((x.mean(), y.mean()))
            clearance.append(x.min() - np.nonzero(head)[1].max() - 1)

    steps = np.linalg.norm(np.diff(centers + centers[:1], axis=0), axis=1)
    ratios = np.array(ratios)
    if not np.isfinite(ratios).all():
        raise ValueError("Missing arm silhouette")
    return {
        "sha256": sha256(raw).hexdigest(), "frames": frames,
        "min_overlap_px": {joint: min(row[joint] for row in contacts) for joint in contacts[0]},
        "fist_gap_min_px": int(min(clearance)), "closest_frame": int(np.argmin(clearance)),
        "fist_travel_y_px": round(float(np.ptp(np.array(centers)[:, 1])), 2),
        "max_step_px": round(float(steps.max()), 2), "seam_step_px": round(float(steps[-1]), 2),
        "poster_arm_area_ratio": round(float(ratios[0, 2]), 3),
        "area_ratio_right_to_left": {
            part: [round(float(values.min()), 3), round(float(values.max()), 3)]
            for part, values in zip(("fist", "forearm", "arm"), ratios.T)
        },
        "poster_fist_px_at_32": small,
        "steady_gaze": check_gaze(movie),
    }
