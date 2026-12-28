"""Keep the standing character, animate his right arm and start with the thumb raised."""
import json

from base import CORE, NAME, ROOT
from rig import END, Scene, keys
from portrait import face
from tailoring import jacket, lapels, neckwear, pocket, shoes, sleeve, trousers
from gesture import arm

# The poster frame shows the completed gesture before the character winks.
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


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    shoes(scene)
    arm(scene)
    shared_start = len(scene.parts)
    trousers(scene)
    jacket(scene)
    neckwear(scene)
    lapels(scene)
    pocket(scene)
    sleeve(scene)
    face(scene)
    rotate_cycle(scene.parts[shared_start:])
    # The open eye stays open through the wink, then both lids meet for the blink.
    p = scene.layer("Blink R", "Orbit R", (651, 420),
                    opacity=[(0, 0), (131, 0), (135, 100), (137, 100), (141, 0), (180, 0)])
    p("lid", "402112", "621 421 C637 411 665 411 681 421 C685 426 681 428 677 427 C659 419 642 419 625 427 C620 427 618 424 621 421")
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
