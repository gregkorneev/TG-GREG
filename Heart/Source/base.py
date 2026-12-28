"""Use the same artist coordinates, vector primitives and master palette as Standing."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
# The standalone release bundles the same core under Source/Base.
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
sys.path.insert(1, str(CORE))

import rig

rig.OUT = ROOT
rig.CX = 492  # Frame the standing figure and the floating heart together.
NAME = "Heart"
