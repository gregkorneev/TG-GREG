"""Use the repository's shared drawings, or the copies bundled in a release."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
    sys.path[1:1] = [str(ROOT.parent / name / "Source") for name in ("Laugh", "Casual", "Tablet")]
sys.path.insert(1, str(CORE))

import rig

rig.OUT = ROOT
rig.UNIT = .744
rig.CX, rig.CY = 610, 448
NAME = "LaughPolo"
