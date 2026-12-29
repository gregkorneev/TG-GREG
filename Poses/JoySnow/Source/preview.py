"""Run with PYTHONPATH=DurovLab/tools:tools from the project root."""
from pathlib import Path

import numpy as np
from preview_imports import preview
from render import Player

folder = Path(__file__).resolve().parents[1]
source = folder / "JoySnow.tgs"
preview(folder, folder.name)
with Player(source, "tlottie") as player, Player(source, "rlottie") as other:
    if player.frames != 180 or other.frames != 180:
        raise ValueError("Expected three seconds of snow at 60 fps")
    for t in range(player.frames):
        a = player.pixels(t)[:, :, 3] > 127
        b = other.pixels(t)[:, :, 3] > 127
        if (a & b).sum() < .99 * (a | b).sum():
            raise ValueError(f"Silhouette mismatch at frame {t}")
    for engine in (player, other):
        gap = np.abs(engine.pixels(0).astype(int) - engine.pixels(179)).mean()
        if gap > 1:
            raise ValueError(f"Check the loop in {engine.engine}")
    frames = [player.still(t) for t in range(0, player.frames, 2)]
    frames[0].save(folder / "Preview/JoySnow.webp", save_all=True, append_images=frames[1:],
                   duration=[33, 34, 33] * 30, loop=0, quality=92, method=4)
