"""Locate the shared exporters in a checkout or a standalone release."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "Source/Base"
if not CORE.exists():
    CORE = ROOT.parent / "Standing/Source"
sys.path.insert(1, str(CORE))

import rig

NAME = "Ksenia-wave"
COMPOSITION = "Ksenia wave"
rig.OUT = ROOT
rig.UNIT = 0.409
rig.CX, rig.CY = 548, 627
