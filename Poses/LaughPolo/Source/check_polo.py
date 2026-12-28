"""Measure coverage on every frame of the exported LaughPolo vector animation."""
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
    report = dict(sha256=sha256(raw).hexdigest(), frames=frames, arms={})
    with ExitStack() as stack:
        def select(*names):
            player = stack.enter_context(isolate(movie, names))
            return lambda f: player.pixels(f, 512)[:, :, 3] >= 128

        head = select("Head")
        neck = select("Polo collar")
        buttons = select("Polo buttons")
        shirt = select("Polo")
        hands = select("Hand L", "Hand R", "Forearm L", "Forearm R")
        coverage = []
        for f in range(frames):
            face, collar, arms = head(f), neck(f), hands(f)
            visible = ~(face | arms)
            coverage.append(((face & (shirt(f) | collar)).sum(), (collar & visible).sum(),
                             (buttons(f) & visible).sum(), (face & arms).sum()))
        contact, fabric, studs, overlap = np.asarray(coverage).T
        report.update(neck_min_px=int(contact.min()), collar_min_px=int(fabric.min()),
                      visible_buttons_min_px=int(studs.min()), hand_face_max_px=int(overlap.max()))
        for side in ("L", "R"):
            shoulder = select("Shoulder " + side)
            forearm = select("Forearm " + side)
            hand = select("Hand " + side)
            elbow, wrist = [], []
            for f in range(frames):
                arm = forearm(f)
                elbow.append((arm & shoulder(f)).sum())
                wrist.append((arm & hand(f)).sum())
            report["arms"][side] = dict(elbow_min_px=int(min(elbow)), wrist_min_px=int(min(wrist)))
    return report
