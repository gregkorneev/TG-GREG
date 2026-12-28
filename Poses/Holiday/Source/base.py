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

# Make room for the cap and the spray of confetti.
rig.OUT = ROOT
rig.UNIT = 0.476
rig.CX, rig.CY = 598, 571
NAME = "Santa"
