"""Generate the holiday scene using the original head and shoes."""
import json

from base import CORE, NAME, ROOT
from rig import Scene
from tailoring import shoes
from winter import trousers, sleeves, coat
from cap import portrait
from popper import hands
from confetti import FAR, NEAR, burst, fan, glints


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME, leather=["26141A", "482422", "753D2B", "9D6442", "F7BD88"]))
    fan(scene, "Far", FAR)
    shoes(scene)
    trousers(scene)
    sleeves(scene)
    coat(scene)
    portrait(scene)
    hands(scene)
    burst(scene)
    fan(scene, "Near", NEAR)
    glints(scene)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
