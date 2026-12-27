"""Verify both Navy poses, their archived releases and reproducible vector outputs."""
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
MODELS = (("Standing", "Navy"), ("Seated", "Laptop"))


def verify_manifest(manifest, read_bytes):
    rows = manifest.decode("utf-8").splitlines()
    for row in rows:
        expected, name = row.split("  ", 1)
        if sha256(read_bytes(name)).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}")
    return len(rows)


def verify_archive(pose):
    label = pose + "-v1"
    with ZipFile(ROOT / "releases" / (label + ".zip")) as archive:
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
    print(f"{folder.name}: {count} checksums, {len(frames)} frames, {len(raw)} bytes.", flush=True)


def rebuild(folder, name):
    with TemporaryDirectory(prefix=".check-", dir=ROOT) as directory:
        dest = Path(directory)
        shutil.copytree(folder / "Source", dest / "Source")
        for subdir in ("Design", "Tests"):
            (dest / subdir).mkdir()
        if folder.name == "Seated":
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
        verify_archive(pose)
        rebuild(ROOT / pose, movie)
