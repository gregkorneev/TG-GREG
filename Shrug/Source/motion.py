"""Plan the shrug in jacket space. Both sides use local X pointing outwards."""
from math import atan2, cos, degrees, hypot, pi, sin

from rig import END

# Individual phrasing, in frames. The shoulder releases first. On the way
# back up the elbow moves away from the ribs before the hand turns over.
#               lower       raise
TIMING = {
    "socket": (22, 62,  88, 120),
    "elbow":  (27, 69,  92, 126),
    "reach":  (34, 76,  93, 125),
    "wrist":  (30, 74,  96, 132),
    "palm":   (34, 77,  98, 133),
    "thumb":  (36, 74, 103, 134),
}
DELAY = {"L": 0, "R": 5}
UPPER = 120
LOWER = 118


def ease(t, start, stop):
    u = min(1, max(0, (t-start)/(stop-start)))
    return (1-cos(pi*u))/2


def lift(t, part):
    a, b, c, d = TIMING[part]
    return 1 - ease(t, a, b) + ease(t, c, d)


def solve(t, side):
    """Compute the two sleeve axes between the shoulder, elbow and wrist."""
    right = side == "R"
    time = (t - DELAY[side]) % END
    shoulder, elbow = lift(time, "socket"), lift(time, "elbow")
    reach, wrist = lift(time, "reach"), lift(time, "wrist")
    hand, thumb = lift(time, "palm"), lift(time, "thumb")
    # A single breath runs across the loop boundary. Give the two arms
    # different weights while holding the gesture and settling into it.
    breath = sin(2*pi*(time-4)/END)
    settle = ease(time, 126, 148) - ease(time, 148, 178)
    accent = ease(time, 109, 130) - ease(time, 130, 149)
    # The elbow glides in a shallow arc while the shoulder rolls up.
    sx = 93 + 11*shoulder + 2*accent
    sy = 550 - (31 if right else 37)*shoulder + 4*settle - 2*breath
    ex = 118 + (33 if right else 28)*elbow + 23*elbow*(1-elbow) - 3*settle + 4*accent
    ey = 648 - (17 if right else 25)*elbow + 29*elbow*(1-elbow) - 3*breath + 6*settle
    # Art-direct the wrist as a point in space. The sleeve foreshortens
    # as the forearm turns toward the viewer, independently of its pitch.
    wx = 149 + (67 if right else 64)*reach + 88*reach*(1-reach) + 3*accent
    wy = 691 - (144 if right else 151)*wrist - 3*breath + 6*settle - 8*accent
    # Unroll the hand gradually as it clears the cuff. Keep the leading
    # palm a little flatter at the top of the gesture.
    angle = 80 - (75 if right else 78)*hand + 4*settle - 3*breath - 4*accent
    angle -= 16*hand*(1-hand)
    pitch = degrees(atan2(wy-ey, wx-ex))
    length = hypot(wx-ex, wy-ey)
    return {
        "socket": (sx, sy),
        "upper_angle": degrees(atan2(sx-ex, ey-sy)),
        "upper_size": (100, 100*hypot(ex-sx, ey-sy)/UPPER),
        "elbow": (ex, ey),
        "pitch": pitch,
        "lower_size": (100*length/LOWER, 100),
        "wrist": (length, 0),
        "palm": angle-pitch,
        "size": (84+6*hand, 86+4*hand),
        "thumb": 19*thumb,
    }


class Arm:
    def __init__(self, side):
        self.side = side
        self.delay = DELAY[side]
        self.tracks = {}
        # Sample the sweeps on each displayed frame, the hold every four.
        times = sorted(set(range(0, END+1, 4)) | set(range(28, 82)) |
                       set(range(92, 143)))
        for t in times:
            for name, value in solve(t, side).items():
                if isinstance(value, float):
                    value = round(value, 2)
                self.tracks.setdefault(name, []).append((t, value))

    def __getitem__(self, name):
        return self.tracks[name]

    def fold(self, a, b, c, d):
        """Blend a drawn contour from raised to relaxed and back."""
        lag = self.delay
        return [(0, 0), (a+lag, 0), (b+lag, 1), (c+lag, 1), (d+lag, 0), (END, 0)]


def through(layer):
    """The motion curves already include the easing. Avoid stops at samples."""
    for track in layer["ks"].values():
        if track["a"]:
            for key in track["k"][:-1]:
                key["o"]["x"] = .015
                key["i"]["x"] = .985
