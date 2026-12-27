"""Generate a vector-only seated pose in the same coordinate system as image3.PNG."""
from base import CORE, NAME, ROOT
from rig import Scene
from character import body, portrait
from chair import chair, armrest
from legs import legs, knee
from typing_pose import arm, fingers, far_arm
from laptop import keyboard, display
import json


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    chair(scene)
    legs(scene)
    far_arm(scene)
    body(scene)
    keyboard(scene)
    arm(scene)
    fingers(scene)
    display(scene)
    knee(scene)
    armrest(scene)
    portrait(scene)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
