"""GREG and Ksenia share one star. The stage and the arm controls use canvas pixels."""
import json

from base import NAME, ROOT, drawing
from rig import Scene, fixed, keys, line
from winterwear import legs, holly, raised_cap, skirt, snow
import greg_arms
import gesture


def read_layers(folder, name):
    layers = json.loads(drawing(folder, name).read_bytes())["layers"]
    names = {layer["ind"]: layer["nm"] for layer in layers}
    for layer in layers:
        if "parent" in layer:
            layer["parent"] = names[layer["parent"]]
    return {layer["nm"]: layer for layer in reversed(layers)}


def include(scene, layers, names, parent, prefix=""):
    """Keep original paths, gradients and local transforms under one placement control."""
    for name in names:
        layer = layers[name]
        key = prefix + name
        scene.layer(key, parent=parent)
        if "parent" in layer:
            layer["parent"] = prefix + layer["parent"]
        scene.current.update({k: v for k, v in layer.items() if k not in ("ind", "nm")})


def ksenia(scene):
    layers = read_layers("KseniaWave", "Ksenia-wave.json")
    scene.layer("Orbit Ksenia", pivot=(0, 0), at=(-82, 43), scale=(67, 67))
    layers["Forearm"]["ks"]["r"] = keys([(0, 22), (44, 27), (90, 19), (142, 26), (180, 22)])
    layers["Wave"]["ks"]["r"] = keys([(0, 0), (57, 3), (77, -15), (97, 10),
                                      (117, -12), (140, 5), (180, 0)])
    # The original bodice is partly hidden by a hand on the hip. Close the side seam.
    p = scene.layer("Bodice lining", "Orbit dress")
    p("edge", "4D0512", "120 316 179 304 156 370 160 395 112 393")
    p("satin", line((115, 355), (163, 360), "BC0014", "780014"),
      "120 324 175 310 153 370 157 392 114 391")
    include(scene, layers, ["Upper arm", "Forearm", "Wave", "Puff sleeves", "Neck",
                            "Scarlet dress", "Frogging", "Head", "Ear", "Chestnut hair",
                            "Gold flower", "Brows", "Nose and smile", "Iris L", "Iris R", "Lashes"],
            "Orbit Ksenia", "Ksenia ")


def greg(scene, layers):
    raised_cap(layers)
    scene.layer("Orbit GREG", pivot=(0, 0), at=greg_arms.ORIGIN, scale=(greg_arms.SCALE*100,)*2)
    include(scene, layers, ["Oxford L", "Oxford R", "Boot tops", "Sleeves", "Jacket", "Belt",
                            "Ear far", "Head", "Hair undershave",
                            "Chestnut quiff", "Ear near", "Orbit L", "Eye L", "Lid L", "Brow L",
                            "Orbit R", "Eye R", "Brow R", "Nose", "Smile",
                            "Velvet cap", "Pom", "Right mitten", "Grasp"], "Orbit GREG")


def tree(scene, layers):
    scene.layer("Orbit tree", pivot=(133.5, 235.42), at=(126.5, -2.42), scale=(105, 110))
    layers["Orbit spruce"]["ks"]["r"] = fixed(0)
    for row, start in zip(("crown", "middle", "lower"), (58, 67, 76)):
        layers["Lights " + row]["ks"]["o"] = keys([
            (0, 0), (start, 0), (start+7, 100), (start+15, 73), (start+25, 100),
            (136, 95), (158, 0), (180, 0)])
    include(scene, layers, ["Planter", "Orbit spruce", "Fir", "Lower boughs", "Middle boughs",
                            "Crown", "Ribbon", "Ornaments", "Bulbs crown", "Lights crown",
                            "Bulbs middle", "Lights middle", "Bulbs lower", "Lights lower"], "Orbit tree")


def build():
    scene = Scene({"name": NAME})
    layers = read_layers("Tree", "Tree.json")
    snow(scene)
    scene.layer("Orbit stage", pivot=(256, 266), at=(0, -5), scale=(84, 84))
    first = len(scene.parts)
    scene.layer("Orbit dress", pivot=(0, 0), at=(-16, -50))
    # Legs are drawn in the body frame, with 50 extra pixels below the waist.
    first_leg = len(scene.parts)
    legs(scene)
    scene.layer("Orbit legs", pivot=(0, 0), at=(-16, 0))
    for layer in scene.parts[first_leg:-1]:
        layer.setdefault("parent", "Orbit legs")
    arms = greg_arms.prepare(layers, gesture.star_heights())
    greg_arms.upper_arm(scene, arms)
    gesture.upper_arm(scene)
    ksenia(scene)
    skirt(scene)
    holly(scene)
    greg(scene, layers)
    tree(scene, layers)
    gesture.place_star(scene, layers)
    greg_arms.forearm(scene, arms)
    gesture.forearm(scene)
    for layer in scene.parts[first:]:
        layer.setdefault("parent", "Orbit stage")
    return scene.movie()


def save_model():
    data = json.dumps(build(), ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (ROOT / "Design" / (NAME + ".json")).write_text(data, encoding="utf-8")


if __name__ == "__main__":
    save_model()
