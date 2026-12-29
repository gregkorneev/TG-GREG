"""Run with PYTHONPATH=DurovLab/tools:tools from the project root."""
from pathlib import Path

from preview_imports import preview
from render import Player

folder = Path(__file__).resolve().parents[1]
preview(folder, folder.name)
with Player(folder / "JoyBall.tgs") as player:
    frames = [player.still(t) for t in range(0, player.frames, 2)]
    frames[0].save(folder / "Preview/JoyBall.webp", save_all=True, append_images=frames[1:],
                   duration=[33, 34, 33] * 30, loop=0, quality=90, method=4)
