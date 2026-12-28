"""Waist-up push-in. Crop the lower garment paths in drawing space without masks."""

from math import cos, pi

from motion import smooth
from rig import keys

CAMERA = "Orbit framing"
PIVOT = 18
BOTTOM = 502
START, PEAK, RELEASE = 36, 74, 118
ZOOM = 1.56
# Sample the same ease on the return. The crop stays just inside the artboard.
SCALES = [
    (t, round(1 + (ZOOM - 1) * (1 - cos(pi * (t - START) / (PEAK - START))) / 2, 4))
    for t in range(START, PEAK + 1)
    if t % 2 == 0 or 40 < t < 66
]


def cycle(rows):
    return rows + [(RELEASE + PEAK - t, v) for t, v in reversed(rows)]


def framing(s):
    s.layer(CAMERA, pivot=(256, PIVOT), scale=cycle([(t, (z * 100, z * 100)) for t, z in SCALES]))
    smooth(s.current, "s")


def mix(a, b, u):
    return [a[k] + (b[k] - a[k]) * u for k in range(2)]


def cut(a, b, c, d, limit):
    """Keep the part above the crop of a cubic that crosses the bottom once."""
    low, high = 0.0, 1.0
    for _ in range(16):
        t = (low + high) / 2
        ab, bc, cd = mix(a, b, t), mix(b, c, t), mix(c, d, t)
        abc, bcd = mix(ab, bc, t), mix(bc, cd, t)
        end = mix(abc, bcd, t)
        if end[1] < limit:
            low = t
        else:
            high = t
    end[1] = limit
    return a, ab, abc, end


def clipped(path, limit):
    # Use a pair of vertices per segment. That way a cut can enter and
    # leave a segment without changing the topology of the animated shape.
    points = path["v"]
    vertices, incoming, outgoing = [], [], []

    def rounded(v):
        return [round(x, 2) or 0 for x in v]

    def diff(a, b):
        return rounded([x - y for x, y in zip(a, b)])

    for i, d in enumerate(points):
        a = points[i - 1]
        b = [x + y for x, y in zip(a, path["o"][i - 1])]
        c = [x + y for x, y in zip(d, path["i"][i])]
        if a[1] > limit and d[1] > limit:
            a = b = [a[0], limit]
            c = d = [d[0], limit]
        elif d[1] > limit:
            a, b, c, d = cut(a, b, c, d, limit)
        elif a[1] > limit:
            d, c, b, a = cut(d, c, b, a, limit)
        vertices.extend([rounded(a), rounded(d)])
        incoming.extend([[0, 0], diff(c, d)])
        outgoing.extend([diff(b, a), [0, 0]])
    return {"i": incoming, "o": outgoing, "v": vertices, "c": True}


def crop_lower_body(layers):
    # Omit repeated keys until the first frame where the cut reaches a shape.
    limits = [(t, round(PIVOT + (BOTTOM - PIVOT) / zoom, 2)) for t, zoom in SCALES]
    for layer in layers:
        for group in layer["shapes"]:
            shape = group["it"][0]
            path = shape["ks"]["k"]
            ys = [y for _, y in path["v"]]
            start = next((i for i, (_, y) in enumerate(limits) if y <= max(ys)), None)
            if start is None:
                continue
            rows = []
            for t, limit in limits[max(0, start - 1) :]:
                rows.append((t, clipped(path, limit)))
                if limit <= min(ys):
                    break
            shape["ks"] = keys(cycle(rows), lambda value: [value])
            smooth({"ks": shape}, "ks")
