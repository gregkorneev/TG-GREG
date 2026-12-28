"""Standing in the burgundy quarter-zip. Navy stays in its own composition."""
import json

from base import CORE, NAME, ROOT
from portrait import face
from rig import Scene
from tailoring import shoes
from denim import jeans
from knit import pullover, neckline
from sleeves import pocket_arm, relaxed_arm


def portrait(s):
    face(s)
    # Keep the original portrait intact and attach its neck to this outfit.
    s.parts[s.ids["Head"] - 1]["parent"] = "Pullover"
    p = s.layer("Lid R", "Orbit R", (650.8, 419.5),
                opacity=[(0, 0), (15, 0), (19, 100), (21, 100), (25, 0), (180, 0)])
    p("lid", "402112", "621 421 C637 409 665 409 681 420 C685 424 681 427 677 426 "
      "C658 417 642 417 625 427 C620 427 618 424 621 421")


def build():
    palette = json.loads((CORE / "wardrobe.json").read_bytes())["Navy"]
    s = Scene(dict(palette, name=NAME))
    shoes(s)
    jeans(s)
    pocket_arm(s)
    pullover(s)
    neckline(s)
    relaxed_arm(s)
    portrait(s)
    return s.movie()


# Store a deterministic vector source for the shared exporters.
def save_model():
    movie = build()
    data = json.dumps(movie, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")
    count = sum(len(layer.get("shapes", [])) for layer in movie["layers"])
    print(f"{NAME} — {len(movie['layers'])} layers, {count} paths")


if __name__ == "__main__":
    save_model()
