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


def motion_stats(x, y, shoulder):
    """Compare the halfway points on the rendered, screen-space trajectories."""
    def halfway(track, start, end):
        mid = (track[start] + track[end]) / 2
        span = track[start:end+1]
        crossed = span >= mid if track[start] < track[end] else span <= mid
        return start + int(np.flatnonzero(crossed)[0])

    peak = int(y.argmin())
    if peak <= 90:
        raise ValueError("The shrug should peak after the relaxed pose")
    # Include the step from 179 back to the poster in the speed limit.
    step = np.hypot(np.roll(x, -1) - x, np.roll(y, -1) - y)
    return dict(
        highest_frame=peak,
        inward_travel_px=round(float(x[90] - x[0]), 2),
        max_hand_step_px=round(float(step.max()), 2),
        loop_step_px=round(float(step[-1]), 2),
        release_lead_frames=halfway(y, 0, 90) - halfway(shoulder, 0, 90),
        lift_lead_frames=halfway(y, 90, peak) - halfway(shoulder, 90, peak))


def inspect():
    raw = (ROOT / (NAME + ".tgs")).read_bytes()
    movie = json.loads(gzip.decompress(raw))
    report = dict(sha256=sha256(raw).hexdigest(), frames=movie["op"], arms={})
    with ExitStack() as stack:
        def see(*names):
            return stack.enter_context(isolate(movie, names))

        jacket = see("Jacket")
        widths = []
        face = see("Head", "Ear near", "Ear far")
        hands = see("Palm L", "Thumb L", "Palm R", "Thumb R")
        cuffs = see("Cuff L", "Cuff R")
        shoulders = see("Shoulder L", "Shoulder R")
        forearms = see("Forearm L", "Forearm R")
        samples = {"L": [], "R": []}
        for frame in range(movie["op"]):
            # Chest and button rows in the 512 px composition, excluding sleeves.
            coat = mask(jacket, frame)
            widths.append([int(coat[y].sum()) for y in (370, 444)])
            head = mask(face, frame)
            # Require four clear pixels even at the maximum reach.
            padded = head
            for axis in (0, 1):
                padded = np.logical_or.reduce([np.roll(padded, d, axis) for d in range(-4, 5)])
            palms = mask(hands, frame)
            sleeves = mask(shoulders, frame)
            elbows = sleeves & mask(forearms, frame)
            joint = palms & mask(cuffs, frame)
            for side, region in (("L", slice(None, 256)), ("R", slice(256, None))):
                hand = palms[:, region]
                y, x = np.nonzero(hand)
                top = np.nonzero(sleeves[:, region])[0].min()
                overlap = np.count_nonzero(padded[:, region] & hand)
                contact = np.count_nonzero(joint[:, region])
                bend = np.count_nonzero(elbows[:, region])
                # Measure from the outer edge toward the jacket on both sides.
                inward = x.mean() if side == "L" else hand.shape[1] - 1 - x.mean()
                samples[side].append((inward, y.mean(), top, overlap, contact, bend))
        report["jacket"] = {name: [min(values), max(values)] for name, values in
                            zip(("chest_width_px", "waist_width_px"), zip(*widths))}
        for side, data in samples.items():
            x, y, top, overlap, contact, bend = np.array(data).T
            poster = {}
            for n in (20, 32, 64, 100):
                split = np.hsplit(mask(hands, 0, n), 2)
                poster[str(n)] = int(split[0 if side == "L" else 1].sum())
            report["arms"][side] = dict(
                hand_rise_px=round(float(y[90] - y[0]), 2),
                shoulder_rise_px=int(top[90] - top[0]),
                **motion_stats(x, y, top),
                min_elbow_overlap_px=int(bend.min()),
                max_buffer_overlap_px=int(overlap.max()),
                min_cuff_overlap_px=int(contact.min()),
                poster_pixels=poster)
    for arm in report["arms"].values():
        if (arm["max_buffer_overlap_px"] or arm["min_cuff_overlap_px"] < 100
                or arm["min_elbow_overlap_px"] < 100):
            raise ValueError("Check the thumb clearance, sleeve and cuff contact")
    return report
