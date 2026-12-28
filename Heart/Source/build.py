"""Use the Navy portrait and tailoring. Start the loop with the heart aloft."""
import json

from base import CORE, NAME, ROOT
from rig import END, Scene, keys, line
from portrait import face
from tailoring import jacket, lapels, neckwear, shoes, sleeve, trousers
from motion import Pose
from arm import upper_arm, lower_arm
from hand import palm, thumb
from silk import silk

# Phase the shared portrait as in Like. The viewer sees the wink after the first beat.
START = 64


def rotate_cycle(item):
    """Start the original motion at a held pose, keeping easing at the loop seam."""
    if isinstance(item, list):
        for child in item:
            rotate_cycle(child)
    elif isinstance(item, dict):
        if item.get("a") != 1 or "k" not in item:
            for child in item.values():
                rotate_cycle(child)
            return
        track = {key["t"]: key["s"] for key in item["k"]}
        # Outside their keyed interval, Lottie properties hold the nearest key.
        assert track[min(track)] == track[max(track)]
        before = max((t for t in track if t <= START), default=min(track))
        after = min((t for t in track if t >= START), default=max(track))
        value = track[before]
        if value != track[after]:
            # Align a nearby extremum of breathing, hair or smile to the cut.
            nearest = min((before, after), key=lambda t: abs(t-START))
            value = track.pop(nearest)
        rotated = {(t-START) % END: v for t, v in track.items()}
        rotated[0] = rotated[END] = value
        item.update(keys(sorted(rotated.items())))


def chest_pocket(scene):
    # Only the piping stays on the jacket. The same piece of silk does the entire trip.
    a, b, c, _, e, _, _ = scene.style["wool"]
    p = scene.layer("Breast pocket", "Jacket")
    p("opening", a, "642 620 688 618 685 632 638 634")
    p("welt", line((673, 620), (673, 631), e, c, b), "645 622 684 620 682 629 640 630")
    p("lip", e, "645 622 684 620 683 622 644 624")


def glance(scene):
    # Shift the catchlights just a few drawing units to lead the reach.
    # The original eye contour, eyelid timing and brow motion are unchanged.
    look = [(0, (0, 0)), (33, (0, 0)), (45, (-4, 3)), (58, (-4, 4)),
            (74, (6, 5)), (109, (6, 5)), (130, (-4, 4)), (147, (-5, 1)),
            (158, (0, 0)), (180, (0, 0))]
    for side in ("L", "R"):
        eye = scene.parts[scene.ids["Eye " + side] - 1]
        lights = [g for g in eye["shapes"] if g["nm"] in ("specular", "soft light")]
        eye["shapes"] = [g for g in eye["shapes"] if g not in lights]
        scene.layer("Gaze " + side, eye["nm"], (0, 0), at=look)
        scene.current["shapes"] = lights


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    motion = Pose()
    shoes(scene)
    trousers(scene)
    upper_arm(scene, motion)
    start = len(scene.parts)
    jacket(scene)
    neckwear(scene)
    lapels(scene)
    chest_pocket(scene)
    sleeve(scene)
    face(scene)
    rotate_cycle(scene.parts[start:])
    # The open eye stays open through the wink, then both lids meet for the blink.
    p = scene.layer("Blink R", "Orbit R", (651, 420),
                    opacity=[(0, 0), (131, 0), (135, 100), (137, 100), (141, 0), (180, 0)])
    p("lid", "402112", "621 421 C637 411 665 411 681 421 C685 426 681 428 677 427 C659 419 642 419 625 427 C620 427 618 424 621 421")
    glance(scene)
    lower_arm(scene, motion)
    palm(scene, motion)
    silk(scene, motion)
    thumb(scene)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
