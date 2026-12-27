"""Check the working model and reproduce its vector exports without changing them."""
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
MODEL = ROOT / "Standing"
MANIFEST = "Tests/SHA256SUMS"


def verify_manifest(manifest, read_bytes):
    rows = manifest.decode("utf-8").splitlines()
    for row in rows:
        expected, name = row.split("  ", 1)
        if sha256(read_bytes(name)).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}")
    return len(rows)


def verify_standing():
    count = verify_manifest((MODEL / MANIFEST).read_bytes(), lambda p: (MODEL / p).read_bytes())
    with ZipFile(ROOT / "releases/Standing-v1.zip") as archive:
        def read_v1(path):
            return archive.read("Standing-v1/" + path)

        archived = verify_manifest(read_v1(MANIFEST), read_v1)
        if len(archive.namelist()) != archived + 1:
            raise ValueError("Unexpected file in the v1 archive")

    def read_json(path):
        return json.loads((MODEL / path).read_bytes())

    movie = read_json("Design/Navy.json")
    raw = (MODEL / "Navy.tgs").read_bytes()
    playback, = read_json("Tests/playback.json")
    frames = read_json("Tests/AfterEffects.json")["Navy"]
    if set(read_json("Source/wardrobe.json")) != {"Navy"} or movie["nm"] != "Navy":
        raise ValueError("The standing model must use the Navy wardrobe")
    if len(raw) > 65536 or json.loads(gzip.decompress(raw)) != movie:
        raise ValueError("Check TGS payload and file size")
    if playback["sha256"] != sha256(raw).hexdigest() or playback["blank"]:
        raise ValueError("Recheck animation playback")
    if [row["frame"] for row in frames] != list(range(movie["ip"], movie["op"])):
        raise ValueError("Missing frame in the After Effects comparison")
    print(f"Standing: {count} checksums, {len(frames)} frames, {len(raw)} bytes. v1 archive OK.", flush=True)


def rebuild():
    with TemporaryDirectory(prefix=".check-", dir=ROOT) as directory:
        dest = Path(directory)
        shutil.copytree(MODEL / "Source", dest / "Source")
        for name in ("Design", "Tests"):
            (dest / name).mkdir()
        for script in ("build.py", "pack.cjs", "illustrator.py", "player.py"):
            cmd = ["node"] if script.endswith(".cjs") else [sys.executable, "-B"]
            subprocess.run([*cmd, "Source/" + script], cwd=dest, check=True)
        for path in ("Design/Navy.json", "Navy.tgs", "Design/Navy.svg", "index.html",
                     "Tests/Bodymovin-TG.json"):
            if (dest / path).read_bytes() != (MODEL / path).read_bytes():
                raise ValueError(f"Output differs from the working model: {path}")
    print("Reproduced JSON, TGS, SVG, offline player and Bodymovin-TG report.")


if __name__ == "__main__":
    verify_standing()
    rebuild()
