"""Head-on work pose. The fixed laptop hides the keyboard and both hands."""
import json

from base import CORE, NAME, ROOT
from rig import Scene
from focus import portrait
from silver import notebook
from sleeves import typing


def build():
    navy = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(navy, name=NAME))
    typing(scene)
    portrait(scene)
    notebook(scene)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
