"""GREG Heart Hands."""

import json

from base import CORE, NAME, ROOT
from gesture import arms, heart
from outfit import outfit
from performance import portrait
from rig import Scene


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    outfit(scene)
    arms(scene)
    heart(scene)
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
