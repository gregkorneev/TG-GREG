"""Verify all poses, their archived releases and reproducible vector outputs."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "Tests/SHA256SUMS"
MODELS = (("Standing", "Navy"), ("Seated", "Laptop"), ("Holiday", "Santa"), ("Like", "ThumbsUp"))


def verify_manifest(manifest, read_bytes):
    rows = manifest.decode("utf-8").splitlines()
    for row in rows:
        expected, name = row.split("  ", 1)
        if sha256(read_bytes(name)).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}")
    return len(rows)


def verify_archive(path):
    label = path.stem
    with ZipFile(path) as archive:
        def read(path):
            return archive.read(label + "/" + path)

        count = verify_manifest(read(MANIFEST), read)
        if len(archive.namelist()) != count + 1:
            raise ValueError(f"Unexpected file in {label}")


def verify_seated_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    for name in ("Chair base", "Oxford planted", "MacBook base", "MacBook lid"):
        layer = layers[name]
        if "parent" in layer or any(prop["a"] for prop in layer["ks"].values()):
            raise ValueError(f"{name} should stay fixed")
    wrist = layers["Typing wrist"]
    if wrist["parent"] != layers["Forearm"]["ind"]:
        raise ValueError("Detached wrist")
    strikes = []
    for digit in ("index", "middle", "ring"):
        finger = layers["Key " + digit]
        if finger["parent"] != wrist["ind"]:
            raise ValueError(f"Detached {digit} finger")
        taps = [k["t"] for k in finger["ks"]["r"]["k"] if k["s"][0] < -5]
        if not taps or any(50 <= t <= 118 for t in taps):
            raise ValueError(f"Unexpected {digit} keystrokes")
        strikes.extend(taps)
    if len(set(strikes)) != len(strikes):
        raise ValueError("Simultaneous keystrokes")


def verify_parents(layers, parents):
    for child, parent in parents.items():
        if layers[child].get("parent") != layers[parent]["ind"]:
            raise ValueError(f"Detached {child}")


def verify_holiday_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    parents = {"Velvet cap": "Head", "Pom": "Velvet cap", "Chestnut quiff": "Head",
               "Frost beard": "Smile", "Left forearm": "Jacket",
               "Party popper": "Right mitten", "Grasp": "Right mitten"}
    if any("moustache" in name.lower() or "mustache" in name.lower() for name in layers):
        raise ValueError("Keep the smile visible above the short beard")
    verify_parents(layers, parents)
    cap = layers["Velvet cap"]["ks"]
    if cap["p"]["k"][1] - cap["a"]["k"][1] < 33:
        raise ValueError("Check the low fit of the cap on the forehead")
    for shoe in ("Oxford L", "Oxford R"):
        if "parent" in layers[shoe] or any(p["a"] for p in layers[shoe]["ks"].values()):
            raise ValueError(f"{shoe} should stay fixed")
    chips = [layer for layer in movie["layers"] if layer["nm"].startswith("Confetti ")]
    if not chips:
        raise ValueError("Missing confetti")
    first = min(k["t"] for layer in chips for k in layer["ks"]["o"]["k"] if k["s"][0] > 0)
    grip = layers["Left forearm"]["ks"]["r"]["k"]
    if not any(k["t"] < first and abs(k["s"][0]) < 6 for k in grip):
        raise ValueError("The second mitten must grip the tube before the burst")
    for layer in chips:
        visibility = layer["ks"]["o"]["k"]
        if visibility[0]["s"] != [0] or visibility[-1]["s"] != [0] or visibility[-1]["t"] >= movie["op"]:
            raise ValueError("Confetti must disappear before the loop repeats")


def verify_like_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    parents = {"Raised sleeve": "Jacket", "Forearm": "Raised sleeve", "Palm": "Forearm",
               "Cuff": "Forearm", "Thumb pad": "Palm", "Gesture accent": "Palm"}
    for name in ("Index", "Middle", "Ring", "Little"):
        parents[name + " finger"] = "Palm"
    verify_parents(layers, parents)
    order = list(layers)
    if not order.index("Trousers") < order.index("Cuff") < order.index("Palm"):
        raise ValueError("Check the pocket and wrist overlap")
    if "Sleeve far" in layers:
        raise ValueError("The new arm replaces the far sleeve")
    # In hand space the tip moves well above the knuckles for the poster frame.
    outline = next(group for group in layers["Palm"]["shapes"] if group["nm"] == "outline")
    curve = outline["it"][0]["ks"]["k"]
    heights = [min(y for x, y in key["s"][0]["v"]) for key in curve]
    if heights[0] != heights[-1] or max(heights) - heights[0] < 30:
        raise ValueError("Check the extension and return of the thumb")
    angles = [key["s"][0] for key in layers["Forearm"]["ks"]["r"]["k"]]
    if angles[0] != angles[-1] or angles[0] - min(angles) < 90:
        raise ValueError("Check the reach from pocket to thumbs up")


def verify_model(folder, name):
    def read(path):
        return (folder / path).read_bytes()

    count = verify_manifest(read(MANIFEST), read)
    movie = json.loads(read(f"Design/{name}.json"))
    raw = read(name + ".tgs")
    playback, = json.loads(read("Tests/playback.json"))
    frames = json.loads(read("Tests/AfterEffects.json"))[name]
    bodymovin, = json.loads(read("Tests/Bodymovin-TG.json"))
    if movie["nm"] != name or (movie["w"], movie["h"], movie["fr"], movie["ip"], movie["op"]) != (512,512,60,0,180):
        raise ValueError(f"Check the {name} composition")
    if len(raw) > 65536 or json.loads(gzip.decompress(raw)) != movie:
        raise ValueError("Check TGS payload and file size")
    if not bodymovin["passed_layer_checks"] or bodymovin["official_compressor_bytes"] != len(raw):
        raise ValueError("Check Bodymovin-TG report")
    if playback["sha256"] != sha256(raw).hexdigest() or playback["blank"] or playback["minimum_margin"] < 1:
        raise ValueError("Recheck animation playback")
    if [row["frame"] for row in frames] != list(range(movie["op"])):
        raise ValueError("Missing frame in the After Effects comparison")
    if any(row["alpha_iou"] < .99 or row["rgb_mae"] >= 1 for row in frames):
        raise ValueError("Check After Effects rendering")
    if folder.name == "Seated":
        verify_seated_rig(movie)
    elif folder.name == "Holiday":
        verify_holiday_rig(movie)
    elif folder.name == "Like":
        verify_like_rig(movie)
    print(f"{folder.name}: {count} checksums, {len(frames)} frames, {len(raw)} bytes.", flush=True)


def rebuild(folder, name):
    with TemporaryDirectory(prefix=".check-", dir=ROOT) as directory:
        dest = Path(directory)
        shutil.copytree(folder / "Source", dest / "Source")
        for subdir in ("Design", "Tests"):
            (dest / subdir).mkdir()
        if (folder / "Source/export.py").is_file():
            shutil.copytree(ROOT / "Standing/Source", dest / "Source/Base")
            scripts = ("export.py",)
        else:
            scripts = ("build.py", "pack.cjs", "illustrator.py", "player.py")
        for script in scripts:
            cmd = ["node"] if script.endswith(".cjs") else [sys.executable, "-B"]
            subprocess.run([*cmd, "Source/" + script], cwd=dest, check=True)
        for path in (f"Design/{name}.json", name + ".tgs", f"Design/{name}.svg", "index.html",
                     "Tests/Bodymovin-TG.json"):
            if (dest / path).read_bytes() != (folder / path).read_bytes():
                raise ValueError(f"Output differs from the working model: {folder.name}/{path}")
    print("Reproduced JSON, TGS, SVG, offline player and Bodymovin-TG report.")


if __name__ == "__main__":
    wardrobe = json.loads((ROOT / "Standing/Source/wardrobe.json").read_bytes())
    if set(wardrobe) != {"Navy"}:
        raise ValueError("Keep the Navy wardrobe")
    for pose, movie in MODELS:
        verify_model(ROOT / pose, movie)
        releases = ROOT / "releases"
        archives = set(releases.glob(f"{pose}-v[0-9]*.zip"))
        archives.add(releases / f"{pose}-v1.zip")  # Every pose has a sealed first release.
        for path in sorted(archives):
            verify_archive(path)
        rebuild(ROOT / pose, movie)
