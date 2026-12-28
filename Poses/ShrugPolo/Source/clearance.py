"""Render isolated layers to measure hand motion and clearance."""
import numpy as np
from render import Player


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
