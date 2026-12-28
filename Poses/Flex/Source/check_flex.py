"""Measure the rendered joints, silhouette clearance and travel, including the seam."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

import numpy as np

from base import NAME, ROOT
from check_laugh import isolate


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    frames = movie["op"]
    contacts, clearance, centers = [], [], []
    with ExitStack() as stack:
        def select(*names):
            player = stack.enter_context(isolate(movie, names))
            return lambda f, size=512: player.pixels(f, size)[:, :, 3] >= 128

        portrait = select("Head", "Ear near", "Ear far", "Chestnut quiff", "Hair undershave")
        fist = select("Fist")
        forearm = select("Forearm R")
        biceps = select("Biceps")
        sleeve = select("Shoulder R", "Sleeve band")
        hip = select("Hip hand")
        side = select("Shoulder L")
        chest = select("Polo", "Polo collar")
        small = int(fist(0, 32).sum())
        # Compare both whole silhouettes before layering either arm over the shirt.
        raised = fist(0) | forearm(0) | biceps(0) | sleeve(0)
        resting = hip(0) | side(0)
        area_ratio = float(raised.sum()) / int(resting.sum())
        for f in range(frames):
            head, hand, lower, upper = portrait(f), fist(f), forearm(f), biceps(f)
            contacts.append([(hand & lower).sum(), (lower & upper).sum(), (upper & sleeve(f)).sum(),
                             (hip(f) & side(f)).sum(), (head & chest(f)).sum()])
            y, x = np.nonzero(hand)
            centers.append((x.mean(), y.mean()))
            clearance.append(x.min() - np.nonzero(head)[1].max() - 1)

    steps = np.linalg.norm(np.diff(centers + centers[:1], axis=0), axis=1)
    joints = ("wrist", "elbow", "sleeve", "hip_arm", "neck")
    return {
        "sha256": sha256(raw).hexdigest(), "frames": frames,
        "min_overlap_px": dict(zip(joints, np.min(contacts, axis=0).tolist())),
        "fist_gap_min_px": int(min(clearance)), "closest_frame": int(np.argmin(clearance)),
        "fist_travel_y_px": round(float(np.ptp(np.array(centers)[:, 1])), 2),
        "max_step_px": round(float(steps.max()), 2), "seam_step_px": round(float(steps[-1]), 2),
        "poster_arm_area_ratio": round(area_ratio, 3),
        "poster_fist_px_at_32": small,
    }
