"""Use the repository's shared drawings, or the copies bundled in a release."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
    sys.path[1:1] = [str(ROOT.parent / name / "Source") for name in ("LaughPolo", "Laugh", "Casual", "Tablet", "Heart")]
sys.path.insert(1, str(CORE))

import rig

rig.OUT = ROOT
rig.UNIT = .682
rig.CX, rig.CY = 670, 449
NAME = "Flex"
