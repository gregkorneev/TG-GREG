"""Use the same artist coordinates, vector primitives and master palette as Standing."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
# The standalone release bundles the same core under Source/Base.
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
    sys.path[1:1] = [str(ROOT.parent / name / "Source")
                     for name in ("Shrug", "LaughPolo", "Laugh", "Casual")]
sys.path.insert(1, str(CORE))

import rig

rig.OUT = ROOT
rig.CX, rig.CY = 613, 438
rig.UNIT = .737
NAME = "ShrugPolo"
