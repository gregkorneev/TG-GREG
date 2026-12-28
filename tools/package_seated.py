"""Make a portable sealed release from a pose directory and its shared source modules."""
from datetime import datetime
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from check import EXTRA_SOURCES, IMPORTS, MODELS, POSES_DIR, ROOT, SHARED

POSES = {pose: name for pose, name in MODELS if pose != "Standing" and pose not in IMPORTS}
SUMS = "Tests/SHA256SUMS"


def inputs(root, patterns):
    for pattern in patterns:
        for file in sorted(root.glob(pattern)):
            if file.is_file() and not file.name.startswith("."):
                yield file.relative_to(root).as_posix(), file.read_bytes()


def manifest(files):
    return "".join(f"{sha256(data).hexdigest()}  {name}\n"
                   for name, data in sorted(files.items())).encode()


def package(version, pose="Seated"):
    model = POSES_DIR / pose
    name = POSES[pose]
    label = pose + "-" + version
    output = ROOT / "releases" / (label + ".zip")
    if output.exists():
        raise FileExistsError(f"Release already exists: {output.name}")
    timestamp = datetime.now().timetuple()[:6]
    files = dict(inputs(model, ("README.md", "index.html", f"{name}.tgs", f"{pose}.aep",
                                f"Design/{name}.*", f"Preview/{name}.webp", "Source/*.py",
                                "Tests/*.json", f"Tests/*-{name}-*.png")))
    (model / SUMS).write_bytes(manifest(files))
    for name, data in inputs(SHARED, ("*.py", "pack.cjs", "player.template.html", "wardrobe.json",
                                      "tlottie.nosimd.wasm", "LICENSE-tlottie", "telegram/*")):
        if name != "build.py":
            files["Source/Base/" + name] = data
    for source in EXTRA_SOURCES.get(pose, ()):
        files["Source/Base/" + source.name] = source.read_bytes()
    files[SUMS] = manifest(files)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            entry = ZipInfo(label + "/" + name, timestamp)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    print(output.name, len(files), "files")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, help="a new release number")
    parser.add_argument("--pose", choices=POSES, default="Seated")
    args = parser.parse_args()
    package(f"v{args.number}", args.pose)
