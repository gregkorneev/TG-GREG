"""The gesture in jacket space. Solve the sleeve lengths from elbow and wrist marks."""
from math import atan2, cos, degrees, hypot, radians, sin

from rig import END

SHOULDER = (538, 557)
GRIP = 86
# Neutral lengths of the two sleeve drawings in arm.py, in drawing units.
UPPER_LENGTH = 138
FOREARM_LENGTH = 115
# Frame, elbow x/y, wrist x/y, angle of fingers in jacket space, hand size.
# Positive local X points out along the forearm. It turns towards the viewer
# and shortens in projection on the way to the opposite lapel.
BLOCKING = [
    (0,   443, 677, 342, 617, -164, 100),
    (11,  446, 682, 343, 622, -166, 100),
    (25,  439, 673, 341, 607, -161, 102),
    (38,  444, 681, 341, 621, -167, 100),
    (48,  447, 690, 345, 641, -164, 100),
    (54,  451, 693, 369, 636, -149,  94),
    (60,  453, 696, 410, 632, -119,  86),
    (66,  469, 702, 489, 641,  -75,  82),
    (72,  493, 692, 565, 635,  -39,  85),
    (78,  502, 688, 595, 638,  -21,  86),
    (82,  501, 690, 595, 641,  -19,  86),
    (89,  484, 698, 565, 687,  -14,  87),
    (96,  463, 707, 530, 735,    6,  90),
    (100, 465, 706, 534, 732,    3,  90),
    (107, 490, 696, 577, 666,  -19,  87),
    (112, 502, 688, 595, 639,  -20,  86),
    (116, 502, 688, 595, 640,  -20,  86),
    (122, 498, 690, 566, 625,  -37,  88),
    (127, 474, 705, 495, 657,  -73,  89),
    (133, 452, 699, 415, 647, -117,  92),
    (138, 451, 687, 364, 624, -146,  96),
    (145, 436, 668, 340, 593, -157, 102),
    (152, 438, 671, 337, 602, -164, 103),
    (163, 447, 683, 344, 626, -168,  99),
    (173, 444, 678, 343, 618, -164, 100),
    (180, 443, 677, 342, 617, -164, 100),
]


def sample(rows, t):
    """Piecewise cubic interpolation with zero speed at the extremes and no overshoot."""
    def slope(i, column):
        if i <= 0 or i >= len(rows) - 1:
            return 0.
        l, m, r = rows[i-1:i+2]
        a = (m[column] - l[column]) / (m[0] - l[0])
        b = (r[column] - m[column]) / (r[0] - m[0])
        return 2*a*b / (a+b) if a*b > 0 else 0.

    if t <= rows[0][0]:
        return rows[0][1:]
    if t >= rows[-1][0]:
        return rows[-1][1:]
    i = next(j for j in range(len(rows)-1) if t <= rows[j+1][0])
    a, b = rows[i:i+2]
    h = b[0] - a[0]
    u = (t - a[0]) / h
    blend = u*u*(3 - 2*u)
    return tuple((1-blend)*a[k] + blend*b[k] +
                 h*u*(1-u)*((1-u)*slope(i, k) - u*slope(i+1, k))
                 for k in range(1, len(a)))


def smooth(layer, *channels):
    # The solver already supplies the easing. Short temporal handles keep
    # the wrist moving through samples, including in the editable AE file.
    for channel in channels:
        for key in layer["ks"][channel]["k"][:-1]:
            key["o"]["x"] = .045
            key["i"]["x"] = .955


class Pose:
    def __init__(self):
        # Sample more densely while the palm crosses the body.
        self.times = sorted(set([row[0] for row in BLOCKING] + list(range(0, END, 6)) +
                                list(range(52, 144, 2))))
        self.tracks = {}
        for t in self.times:
            ex, ey, wx, wy, angle, size = sample(BLOCKING, t)
            dx, dy = ex-SHOULDER[0], ey-SHOULDER[1]
            axis = degrees(atan2(wy-ey, wx-ex))
            reach = hypot(wx-ex, wy-ey)
            self.put("shoulder", t, degrees(atan2(-dx, dy)))
            self.put("upper", t, (100, 100 * hypot(dx, dy) / UPPER_LENGTH))
            self.put("elbow", t, (ex, ey))
            self.put("axis", t, axis)
            self.put("sleeve", t, (100 * reach / FOREARM_LENGTH, 100))
            self.put("wrist", t, (reach, 0))
            self.put("hand", t, angle-axis)
            self.put("size", t, (size, size))

    def put(self, name, t, value):
        self.tracks.setdefault(name, []).append((t, round(value, 2) if isinstance(value, float) else value))

    def __getitem__(self, name):
        return self.tracks[name]


def pinch(t):
    _, _, wx, wy, angle, size = sample(BLOCKING, t)
    d = GRIP * size / 100
    return wx + cos(radians(angle))*d, wy + sin(radians(angle))*d
