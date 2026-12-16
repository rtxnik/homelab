from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from layout import dimensions
c = dimensions()
fit = c["fit"]


def test_def_1():
    assert c["board"] == [[-78.65,224.84],[78.83,201.98],[-78.65,69.9],[78.83,69.9]]


def test_def_2():
    assert c["width"] <= 208 and 250 <= c["face_width"] <= 254
    assert max(c["post_x"], c["panel_x"]) + 5 <= c["width"]/2


def test_def_3():
    assert c["jaw_gap"] == c["dock_width"] + 2*fit["FIT-SLIDE"]
    w,h,b = c["bezel"]
    assert min((w-147.5)/2,85.1-b,b+h-127.6) >= fit["FIT-FREE"]
    assert c["height"]-c["lid_recess"]-126.8 >= fit["CLR-AIR"]


def test_def_4():
    assert abs(c["io_bottom"] - (c["pcb_top"]-3.81)) < 0.01
    assert 0.94 <= c["rim"] <= 1.32


def test_def_10():
    assert c["post_d"] >= c["bore"] + 5
    assert c["bore"] == c["insert_od"]+fit["IF-PRESS"]
    assert c["bore_depth"] >= c["insert_length"]+1.5


def test_def_5():
    assert c["counterbore"] == 1 and c["jaw_wall"] == 2


def test_def_6():
    assert c["access"] == 8
    assert c["dock_y"] == [52.35,131.55] and c["dock_offsets"] == [10,21.8]


def test_def_7():
    assert c["sink"] == 6.2 and len(c["lid_y"]+c["panel_z"])*2 == 10


def test_def_9():
    assert c["tab_depth"] >= 2


def test_def_8():
    assert not c["rear_decor"]
