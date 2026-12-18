"""Measure emitted geometry, independent of the CAD feature constructors."""
from functools import lru_cache
from pathlib import Path
from itertools import product
import tomllib
import numpy as np
import trimesh
from build123d import import_step

out = Path(__file__).resolve().parents[2]/"out/x10sdv"
# Read the selected calibration independently of the CAD feature functions.
config = tomllib.loads((out.parents[1]/"x10sdv/config.toml").read_text())
pilot_d = round(config["insert_od"]+config["fit"]["IF-PRESS"],3)
pilot_depth = max(7.2,np.ceil(round((config["insert_length"]+1.5)*5,6))/5)


@lru_cache(None)
def system_parts():
    return {part.label:part for part in import_step(out/"system.step").children}


@lru_cache(None)
def geometry(name):
    return import_step(out/f"{name}.step").solids()[0]


def inside(name, *point):
    return geometry(name).is_inside(point)


def test_board():
    for x,y in [(-78.65,224.84),(78.83,201.98),(-78.65,69.90),(78.83,69.90)]:
        assert not inside("base",x,y,8)
        assert inside("base",x+3,y,9.34)
        assert not inside("base",x+3,y,9.36)


def test_envelope_and_slots():
    assert np.allclose(trimesh.load_mesh(out/"base.stl").extents,[208,237,128.4])
    assert np.allclose(trimesh.load_mesh(out/"rear.stl").extents,[208,128.4,11.6])
    for x,z in product([-118.26,118.26],[5.9,37.7,94.8,126.6]):
        for delta in (-4.9,4.9):
            assert not inside("panel",x+delta,z,2)
        assert inside("panel",x+5.1,z,2)


def test_cage_clearance():
    for x,s in [(-61.25,-1),(85.25,1)]:
        assert inside("deck",x+.05*s,70,15)
        assert not inside("deck",x-.05*s,70,15)
    for x,z in product([-62.25,86.25],[84.21,127.71]):
        assert not inside("panel",x,z,2)
    assert np.isclose(trimesh.load_mesh(out/"lid.stl").extents[2],3.6)


def test_io_frame():
    for x in (-70,86):
        assert not inside("rear",-x,7.15,.6)
        assert not inside("rear",-x,51.58,.6)
        assert inside("rear",-x,7.13,.6)
        assert inside("rear",-x,51.60,.6)
        assert inside("rear",-x,6,1.19)
        assert not inside("rear",-x,6,1.21)


def test_jaw_seats():
    for x,s in [(-61.25,-1),(85.25,1)]:
        for y,z in product([52.35,131.55],[13.6,25.4]):
            assert inside("deck",x+s*.95,y+2.5,z)
            assert not inside("deck",x+s*1.05,y+2.5,z)


def test_driver_path():
    for x,y,z in product([-102.5,102.5],[52.35,131.55],[95.0,106.8]):
        assert not inside("base",x,y+3.95,z)
        assert inside("base",x,y+4.05,z)


def test_countersinks():
    for name, ys, height in [("panel",[16.1,116.5],4),("lid",[18,120,230],3.6),("rear",[16.1,112.1],3)]:
        for x,y in product(([-99,99] if name=="lid" else [-98.5,98.5]),ys):
            assert not inside(name,x+3.3,y,height-.1)
            assert inside(name,x+3.3,y,height-.3)


def test_no_false_rear_bolts():
    assert np.isclose(geometry("base").bounding_box().max.Y,237)
    for x,z in product((-98.5,98.5),(16.1,112.1)):
        assert not inside("rear",-x,z,1.0)
        assert not inside("base",x,236,z)
        assert inside("base",x,225.9,z)
    assert not any("rear_screw" in p.label for p in system_parts().values())


def test_pcie_tab():
    assert inside("base",-89,236,4.59)
    assert not inside("base",-89,236,4.61)
    assert inside("base",-92,236,7.6)
    assert not inside("rear",92.8,81,6.2)
    assert inside("rear",92.8,81,4.29)
    assert not inside("rear",83.5,85,1.5)


def test_insert_depth():
    for x,y in product([-99,99],[18,120,230]):
        assert inside("base",x,y,128.4-pilot_depth-.01)
        assert not inside("base",x,y,128.4-pilot_depth+.01)
        assert inside("base",x+pilot_d/2+.01,y,126)


def test_fans():
    for x in [35,-30]:
        assert not inside("rear",x+28.4,95,1)
        assert inside("rear",x+28.6,95,1)
        for dx,dz in product([-25,25],repeat=2):
            assert not inside("rear",x+dx,95+dz,1)
            assert not inside("rear",x+dx+2.69,95+dz,1)
            assert inside("rear",x+dx+2.71,95+dz,1)


def test_welded_meshes():
    for name in ("panel","base","lid","deck","bridge","rear","insert","strap","shield","jaw","gauge","first-layer"):
        mesh = trimesh.load_mesh(out/f"{name}.stl",process=False)
        # Original analyze.py weld: collapse the triangle soup on a 1e-4 mm grid.
        mesh.merge_vertices(digits_vertex=4)
        assert mesh.body_count == 1 and mesh.is_volume, name


def test_two_layer_trial_reproduces_bridge_footprint():
    trial = geometry("first-layer")
    bounds = trial.bounding_box()
    assert abs(bounds.min.Z) < .001 and abs(bounds.max.Z - .4) < .001
    assert trial.cut(geometry("bridge")).volume < .001
    floor = min(geometry("bridge").faces(), key=lambda f: f.center().Z)
    assert abs(trial.volume - .4 * floor.area) < .001


def test_coupon_boundaries():
    for sign in (-1,1):
        assert not inside("jaw",sign*73.24,4,9)
        assert inside("jaw",sign*73.26,4,9)
    assert inside("shield",35,7.13,.6)
    assert not inside("shield",35,7.15,.6)
    assert not inside("shield",35,51.58,.6)
    assert inside("shield",35,51.60,.6)
    assert inside("shield",35,5,1.19)
    assert not inside("shield",35,5,1.21)


def test_board_driver_paths_with_deck_removed():
    # Full access from above at all four mounts before the deck and card go in.
    from build123d import Solid, Plane
    for x,y in [(-78.65,224.84),(78.83,201.98),(-78.65,69.90),(78.83,69.90)]:
        shaft = Solid.make_cylinder(4.5,130,Plane(origin=(x,y,11)))
        assert geometry("base").distance_to(shaft) > .5


def test_deck_insert_depth_and_straight_entry():
    for x,y in [(-94,33.5),(94,33.5),(94,150)]:
        assert inside("base",x,y,81.4-pilot_depth-.01)
        assert not inside("base",x,y,81.4-pilot_depth+.01)
        assert not inside("base",x,y,81.39)
        assert inside("base",x+pilot_d/2+.01,y,81.39)
        assert not inside("deck",x,y,2)
    assert inside("base",-99,150,87.99)
    assert not inside("base",-99,150,88.01)
    assert not inside("bridge",-66.5,150,10)
