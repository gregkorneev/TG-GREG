"""Use the repository's shared drawings, or the copies bundled in a release."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
    sys.path[1:1] = [str(ROOT.parent / name / "Source") for name in ("Tablet", "Heart")]
sys.path.insert(1, str(CORE))

import rig

rig.OUT = ROOT
# Draw the outfit in composition pixels. Head keeps the master drawing grid.
rig.UNIT = 1
rig.CX = rig.CY = 256
NAME = "HeartHands"
