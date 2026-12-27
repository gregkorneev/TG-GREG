"""Assemble the front-facing tablet scene back to front."""
import json

from base import CORE, NAME, ROOT
from rig import Scene
from reader import reader
from writing import write_note
from hardware import tablet


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME))
    reader(scene)
    write_note(scene)
    tablet(scene)
    return scene.movie()


# Reproducible Lottie input for the shared exporters.
def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
