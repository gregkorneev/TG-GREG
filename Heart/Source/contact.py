"""Check actual rendered contact and legibility on the exported TGS, independently of the rig."""
from contextlib import ExitStack
from copy import deepcopy
import gzip
from hashlib import sha256
import json

import numpy as np
from render import Player
from base import NAME, ROOT


def isolate(movie, names, contour=None):
    # Keep transforms, including on hidden ancestors. Replacing the unused
    # shape layers with nulls preserves the original hierarchy in tlottie.
    model = deepcopy(movie)
    for layer in model["layers"]:
        if layer["nm"] not in names:
            layer.pop("shapes", None)
            layer["ty"] = 3
        elif contour:
            layer["shapes"] = [g for g in layer["shapes"] if g["nm"] == contour]
    return Player(model)


def bounds(mask):
    y, x = np.nonzero(mask)
    return [int(k) for k in (x.min(), y.min(), x.max()+1, y.max()+1)]


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    contacts, gaps, poster, pocket = [], [], {}, []
    overflow = overlap = 0
    with ExitStack() as stack:
        def see(*names, contour=None):
            return stack.enter_context(isolate(movie, names, contour))

        scene = stack.enter_context(Player(raw))
        silk = see("Silk heart", "Heart reflections")
        edge = see("Silk heart", contour="silhouette")
        head = see("Head", "Ear near", "Ear far", "Chestnut quiff", "Hair undershave")
        palm = see("Thumb", "Palm", "Index finger", "Middle finger", "Ring finger", "Little finger")
        thumb = see("Thumb")
        for t in range(movie["op"]):
            alpha = silk.pixels(t)[:, :, 3]
            shape = alpha >= 128
            outside = edge.pixels(t)[:, :, 3] < 2
            overflow = max(overflow, int(alpha[outside].max()))
            overlap = max(overlap, int(np.count_nonzero(shape & (head.pixels(t)[:, :, 3] >= 128))))
            if 62 <= t <= 79 or 113 <= t <= 130:
                contacts.append(int(np.count_nonzero(shape & (thumb.pixels(t)[:, :, 3] >= 128))))
            if t <= 42 or t >= 149:
                gaps.append(bounds(palm.pixels(t)[:, :, 3] >= 128)[1] - bounds(shape)[3])
            if 90 <= t <= 102:
                pocket.append(int(np.count_nonzero(shape & (palm.pixels(t)[:, :, 3] < 128))))
            if t in (27, 72, 96, 114, 123, 134, 141, 153):
                scene.still(t, 512).save(ROOT / "Tests" / f"TGS-{NAME}-{t:03d}.png")
        for size in (32, 64, 100, 512):
            mask = silk.pixels(0, size)[:, :, 3] >= 128
            x, y, right, bottom = bounds(mask)
            image = scene.pixels(0, size)
            red = (image[:, :, 0].astype(int) - image[:, :, 1]) > 70
            poster[str(size)] = dict(width=right-x, height=bottom-y, red_pixels=int((mask & red).sum()))
    report = dict(sha256=sha256(raw).hexdigest(), frames=movie["op"], poster=poster,
                  min_hover_gap_px=min(gaps), min_grip_overlap_px=min(contacts),
                  min_visible_pocket_px=min(pocket), max_face_overlap_px=overlap,
                  max_alpha_outside_silk=overflow)
    print(report, flush=True)
    if min(gaps) < 3 or min(contacts) < 25 or min(pocket) < 60:
        raise ValueError("Check hover, contact at the thumb and pocket reveal")
    if overlap or overflow > 8 or poster["32"]["red_pixels"] < 30:
        raise ValueError("Check head clearance, silk details and the small poster")
    return report


if __name__ == "__main__":
    data = inspect()
    (ROOT / "Tests/Heart.json").write_text(json.dumps(data, indent=2) + "\n")
