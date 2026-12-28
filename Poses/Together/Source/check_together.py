"""Measure the silhouette overlaps in the actual compressed composition."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json

from render import Player
from base import NAME, ROOT


def inspect():
    raw = (ROOT / f"{NAME}.tgs").read_bytes()
    movie = json.loads(gzip.decompress(raw))
    with ExitStack() as stack:
        def mask(*names):
            # Keep the transform hierarchy when rendering just part of the shot.
            layers = [layer if layer["nm"] in names else
                      {**{k: v for k, v in layer.items() if k != "shapes"}, "ty": 3}
                      for layer in movie["layers"]]
            player = stack.enter_context(Player(dict(movie, layers=layers)))
            return lambda f, size=512: player.pixels(f, size)[:, :, 3] >= 128

        star = mask("Gold star", "Star socket")
        crown = mask("Crown")
        palm, mitten = mask("Palm"), mask("Mitten")
        left, right = mask("Ksenia forearm"), mask("GREG forearm")
        upper_l, upper_r = mask("Ksenia upper arm"), mask("GREG upper sleeve")
        eyes = mask("Ksenia Iris L", "Ksenia Iris R", "Ksenia Lashes", "Eye L", "Lid L", "Eye R")
        bulbs = [mask("Lights " + row) for row in ("crown", "middle", "lower")]
        grip, contact, joints, obscured = [], [], [], []
        for f in range(movie["op"]):
            gold, hand, glove = star(f), palm(f), mitten(f)
            a, b = left(f), right(f)
            grip.append((int((gold & hand).sum()), int((gold & glove).sum())))
            contact.append(int((gold & crown(f)).sum()))
            joints.append(int(min((hand & a).sum(), (glove & b).sum(),
                                  (a & upper_l(f)).sum(), (b & upper_r(f)).sum())))
            obscured.append(int(((hand | glove | gold) & eyes(f)).sum()))
        report = {
            "sha256": sha256(raw).hexdigest(),
            "frames": len(grip),
            "grip_min_px": [min(side) for side in zip(*(grip[:67] + grip[156:]))],
            "released_max_px": max(max(pair) for pair in grip[86:133]),
            "seated_min_px": min(contact[54:164]),
            "wrist_elbow_min_px": min(joints),
            "eye_overlap_max_px": max(obscured),
            "light_on": [next(f for f in range(movie["op"]) if row(f, 128).any()) for row in bulbs],
            "poster_star_32px": int(star(0, 32).sum()),
        }
    print(report)
    return report


if __name__ == "__main__":
    inspect()
