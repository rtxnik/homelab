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
    assert min((w-147.5)/2,84.6-b,b+h-127.1) >= fit["FIT-FREE"]
    assert c["height"]-126.3 >= fit["CLR-AIR"]
    assert c["bridge_z"]-c["hba_top"] >= fit["CLR-AIR"]
    assert c["bay_cut"]-c["hba_left"]-c["hba_width"] >= fit["CLR-AIR"]
    assert c["dock_z"] == 85.0


def test_def_4():
    assert abs(c["io_bottom"] - (c["pcb_top"]-3.81)) < 0.01
    assert 0.94 <= c["rim"] <= 1.32
    assert (c["io_width"], c["io_height"]) == (158.75,44.45)
    assert abs(c["io_window_x_offset"]-(-78.65-45.72+53.24)) < .01
    assert abs(c["depth"]-c["rear_depth"]-224.84-12.27) <= .25


def test_def_10():
    assert c["post_d"] >= c["bore"] + 5
    assert c["bore"] == c["insert_od"]+fit["IF-PRESS"]
    assert c["bore_depth"] >= c["insert_length"]+1.5


def test_def_5():
    assert c["counterbore"] == 2 and c["jaw_wall"] == 3
    land = c["jaw_wall"]-c["counterbore"]
    assert land == 1
    assert 2.5-land-fit["FIT-SLIDE"] == 1.25


def test_def_6():
    assert c["access"] == 8
    assert c["dock_y"] == [52.35,131.55] and c["dock_offsets"] == [10,21.8]


def test_def_7():
    assert c["sink"] == 6.2 and len(c["lid_y"]+c["panel_z"])*2 == 10


def test_def_9():
    assert c["tab_depth"] >= 2


def test_def_8():
    assert c["rear_depth"] == 3 and c["rear_z"] == [16.1,112.1]


def test_reject_inserts_that_leave_a_thin_wall_or_cannot_be_captured(tmp_path):
    import pytest
    spec = Path(__file__).resolve().parents[1]/"config.toml"
    sample = tmp_path/"config.toml"
    for key,old,new in (("insert_od",4.6,5.1),("insert_od",4.6,4.2),("insert_length",5.7,6.5)):
        sample.write_text(spec.read_text().replace(f"{key} = {old}",f"{key} = {new}"))
        with pytest.raises(ValueError, match="insert"):
            dimensions(sample)


def test_fastener_engagement():
    # Underhead length for cap heads, overall length for flat heads.
    for grip,length in [(1.6+.5,6),(c["deck_thickness"]+.5,8),(c["lid_depth"],8)]:
        assert 3.5 <= length-grip <= c["insert_length"]-.75
    for grip in (c["face_depth"],c["rear_depth"]):
        # Through the whole pocket plus one full M3 pitch, short of the blind end.
        assert 6.8+.5 < 12-grip < 11-1


def test_nut_slots_follow_the_same_fit_as_their_samples(tmp_path):
    source = Path(__file__).resolve().parents[1]/"config.toml"
    trial = tmp_path/"changed.toml"
    trial.write_text(source.read_text().replace("FIT-TIGHT = 0.20","FIT-TIGHT = 0.30"))
    adjusted = dimensions(trial)
    assert (c["nut_bottom"],c["nut_roof"],c["nut_end"],c["bridge_nut_floor"]) == (2.9,2.8,3.4,10.8)
    for key in ("pocket","nut_width","nut_bottom","nut_end"):
        assert adjusted[key] > c[key]
    assert adjusted["bridge_nut_floor"] < c["bridge_nut_floor"]


def test_shared_template_and_sample_datums():
    assert c["pcie_center"] == -77.08
    assert c["controls"] == [(-81,116,12.8),(-81,88,3.4),(-72,99,4),(-81,99,4),(-90,99,4)]
    assert round(c["blade_body"]+c["tongue_height"],2) == c["blade_height"]
    assert c["bridge_deck_x"]+3.5 <= c["bridge_right"]


def test_boss_twice_the_insert_diameter_even_when_the_wall_passes(tmp_path):
    import pytest
    source = Path(__file__).resolve().parents[1]/"config.toml"
    trial = tmp_path/"oversize.toml"
    # A 5.6 pilot in a 10.6 seat has a 2.5 ring but fails the OD ratio.
    trial.write_text(source.read_text().replace("insert_od = 4.6","insert_od = 5.4")
                     .replace("boss_min_d = 10","boss_min_d = 10.6"))
    with pytest.raises(ValueError, match="insert"):
        dimensions(trial)


def test_centred_cage_shims_bound_the_screw_reach():
    from itertools import product
    land = c["jaw_wall"]-c["counterbore"]
    # Digital jaw acceptance, metal drawing tolerance, ±0.05 side bias.
    for opening,width,bias in product((146.4,146.6),(145.9,146.1),(-.05,.05)):
        gap = (opening-width)/2+bias
        reach = 2.5-land-gap
        assert 1.1-1e-6 <= reach <= 1.4+1e-6
