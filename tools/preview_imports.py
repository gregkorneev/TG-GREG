"""Render imported TGS files with both local players. Requires DurovLab/tools on PYTHONPATH."""
from hashlib import sha256
import json

from render import Player


def preview(folder, name):
    source = folder / (name + ".tgs")
    report = {"sha256": sha256(source.read_bytes()).hexdigest()}
    tests = folder / "Tests"
    for engine in ("tlottie", "rlottie"):
        with Player(source, engine) as player:
            frames = set()
            margin = 512
            for n in range(player.frames):
                pixels = player.pixels(n)
                y, x = pixels[:, :, 3].nonzero()
                if not len(y):
                    raise ValueError(f"{source}: blank frame {n} in {engine}")
                margin = min(margin, x.min(), y.min(), 511 - x.max(), 511 - y.max())
                frames.add(sha256(pixels).digest())
            if engine == "tlottie":
                player.still(0).save(tests / f"TGS-{name}-000.png")
            report[engine] = dict(frames=player.frames, fps=player.fps, distinct=len(frames),
                                  minimum_margin=int(margin))
    print(name, report, flush=True)
    (tests / "playback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    from check import IMPORTS, MODELS, POSES_DIR

    for pose, name in MODELS:
        if pose in IMPORTS:
            preview(POSES_DIR / pose, name)
