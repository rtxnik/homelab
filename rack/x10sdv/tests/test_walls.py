"""Reject thin or discontinuous skins even when slicer summary totals look good."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from walls import check_brim, check_sections


def test_brim_meets_both_sides_of_bridge(tmp_path):
    job = tmp_path/"bridge.gcode"
    # X = 175, 0.5 mm wide roads. The straight rear pass stays attached.
    front = "G1 X174 Y163.779\nG1 X176 E0.1\n"
    tracks = (";Z:0.2\n;WIDTH:0.5\n;TYPE:Brim\n" + front +
              "G1 X174 Y186.221\nG1 X176 E0.1\n;TYPE:Outer wall\n"
              "G1 X174 Y164.257\nG1 X176 E0.1\nG1 X174 Y185.743\nG1 X176 E0.1\n")
    job.write_text(tracks)
    check_brim(job)
    for fault in (tracks.replace(front,""),tracks.replace("164.257","164.407"),
                  tracks.replace(";Z:0.2",";Z:0.4"),tracks.replace("Outer wall","Inner wall")):
        job.write_text(fault)
        with pytest.raises(ValueError,match="brim"):
            check_brim(job)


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
