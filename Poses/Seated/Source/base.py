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

# The seated silhouette is taller than Standing in the 1254 px concept drawing.
rig.OUT = ROOT
rig.UNIT = 0.48
rig.CX, rig.CY = 627, 612
NAME = "Laptop"
