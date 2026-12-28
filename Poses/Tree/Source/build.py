"""GREG Tree. Keep the portrait, outfit, wink and confetti cue from Holiday."""
import json

from base import CORE, NAME, ROOT
from rig import Scene
from tailoring import shoes
from winter import trousers, coat
from cap import portrait
from confetti import burst, fan
from evergreen import fir, topper
from reach import arms, reach

# At full extension the left hand and the star share the space below the pom.
# Keep the foil to the sides of the eyes and let the larger pieces fall behind
# the tree. Use the launch timing and metal colours from Holiday.
BACK = (
    (881, 245, 745, 0, 24, 45, 0, "star"),
    (830, 112, 411, 1, 27, 40, 1, "curl"),
    (874, 415, 853, 2, 17, 41, 3, "strip"),
    (856, 321, 597, 3, 21, 51, 2, "strip"),
    (861, 531, 936, 4, 17, 44, 1, "strip"),
    (760, 99, 492, 0, 27, 44, 0, "star"),
    (64, 121, 693, 2, 29, 48, 2, "strip"),
    (-37, 219, 792, 1, 25, 46, 0, "star"),
    (239, 149, 772, 3, 23, 51, 1, "curl"),
    (13, 392, 867, 2, 19, 43, 3, "strip"),
)
FRONT = (
    (-54, 312, 708, 0, 20, 44, 2, "curl"),
    (94, 181, 395, 1, 22, 45, 0, "star"),
    (-35, 507, 668, 2, 15, 37, 4, "strip"),
    (201, 214, 400, 1, 20, 42, 1, "strip"),
    (312, 125, 370, 2, 24, 42, 0, "strip"),
    (316, 374, 675, 1, 16, 41, 2, "strip"),
    (381, 237, 671, 4, 21, 49, 0, "star"),
    (348, 462, 856, 5, 14, 39, 1, "strip"),
    (180, 336, 416, 1, 21, 36, 3, "strip"),
    (220, 121, 318, 3, 31, 47, 5, "strip"),
)


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    scene = Scene(dict(palette, name=NAME, leather=["26141A", "482422", "753D2B", "9D6442", "F7BD88"]))
    fan(scene, "Far", BACK)
    fir(scene)
    shoes(scene)
    trousers(scene)
    arms(scene)
    coat(scene)
    portrait(scene)
    reach(scene)
    topper(scene)
    burst(scene)
    fan(scene, "Near", FRONT)
    return scene.movie()


def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
