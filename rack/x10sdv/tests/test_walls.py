"""Reject thin or discontinuous skins even when slicer summary totals look good."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from walls import check_sections


def crosspiece(path, lines=6, width=.4, skip=None):
    # Small straight-line subset of the 22 mm crosspiece on the K2 plate.
    with path.open("w") as output:
        output.write(f";WIDTH:{width}\n;TYPE:Inner wall\n")
        for layer in range(6,96):
            output.write(f";Z:{layer/5}\n")
            for sign in (-1,1):
                for i in range(lines):
                    if (layer,sign,i)==skip:
                        continue
                    y = 175+sign*(11-(i+.5)*width)
                    output.write(f"G1 X174 Y{y:.3f}\nG1 X176 E0.1\n")


def test_crosspiece_skins(tmp_path):
    job = tmp_path/"bridge.gcode"
    crosspiece(job)
    assert check_sections("bridge",job)==90


@pytest.mark.parametrize("defect",[
    {"lines":5,"width":.45},  # thick enough, missing one perimeter
    {"width":.3},             # six lines, only 1.8 mm thick
    {"skip":(61,-1,2)},       # gap in a single layer
])
def test_reject_weak_crosspiece(tmp_path,defect):
    job = tmp_path/"bridge.gcode"
    crosspiece(job,**defect)
    with pytest.raises(ValueError,match="thin wall"):
        check_sections("bridge",job)
