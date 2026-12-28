"""Shared rig and the two editable Lottie drawings in a checkout or release."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
    sys.path.insert(1, str(ROOT.parent / "Heart/Source"))
sys.path.insert(1, str(CORE))

import rig

rig.OUT = ROOT
rig.UNIT = 1
rig.CX = rig.CY = 256
NAME = "Together"


def drawing(folder, name):
    path = CORE / name
    return path if path.is_file() else ROOT.parent / folder / "Design" / name
