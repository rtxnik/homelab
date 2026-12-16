"""Measure emitted geometry, independent of the CAD feature constructors."""
from functools import lru_cache
from pathlib import Path
from itertools import product
import numpy as np
import trimesh
from build123d import import_step

out = Path(__file__).resolve().parents[2]/"out/x10sdv"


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
    assert np.allclose(trimesh.load_mesh(out/"base.stl").extents,[208,240,128.4])
    for x,z in product([-118.26,118.26],[5.9,37.7,94.8,126.6]):
        for delta in (-4.9,4.9):
            assert not inside("panel",x+delta,z,2)
        assert inside("panel",x+5.1,z,2)


def test_cage_clearance():
    for x,s in [(-89.25,-1),(57.25,1)]:
        assert inside("base",x+.05*s,70,100)
        assert not inside("base",x-.05*s,70,100)
    for x,z in product([-90.25,58.25],[84.61,128.11]):
        assert not inside("panel",x,z,2)
    assert np.isclose(trimesh.load_mesh(out/"lid.stl").extents[2],3)


def test_io_frame():
    for x in (-73.77,84.96):
        assert not inside("base",x,239.5,7.15)
        assert not inside("base",x,239.5,51.58)
        assert inside("base",x,239,7.13)
        assert not inside("base",x,238.79,6)
        assert inside("base",x,238.81,6)


def test_jaw_seats():
    for x,s in [(-89.25,-1),(57.25,1)]:
        for y,z in product([52.35,131.55],[95.5,107.3]):
            assert inside("base",x+s*.95,y+2.5,z)
            assert not inside("base",x+s*1.05,y+2.5,z)


def test_driver_path():
    for x,y,z in product([-102.5,102.5],[52.35,131.55],[95.5,107.3]):
        assert not inside("base",x,y+3.95,z)
        assert inside("base",x,y+4.05,z)


def test_countersinks():
    for name, ys, height in [("panel",[16,116.5],4),("lid",[18,120,230],3)]:
        for x,y in product([-99,99],ys):
            assert not inside(name,x+2.95,y,height-.1)
            assert inside(name,x+2.95,y,height-.3)


def test_no_false_rear_bolts():
    assert np.isclose(geometry("base").bounding_box().max.Y,240)
    assert not any("rear_screw" in p.label for p in import_step(out/"system.step").children)


def test_pcie_tab():
    assert inside("base",-89,235,8.59)
    assert not inside("base",-89,235,8.61)
    assert inside("base",-92,235,10)
    assert not inside("base",-83.5,233,86)


def test_insert_depth():
    for x,y in product([-99,99],[18,120,230]):
        assert inside("base",x,y,121.19)
        assert not inside("base",x,y,121.21)
        assert inside("base",x+2.41,y,126)


def test_fans():
    for x in [-35,30]:
        assert not inside("base",x+28.4,239,95)
        assert inside("base",x+28.6,239,95)
        for dx,dz in product([-25,25],repeat=2):
            assert not inside("base",x+dx,239,95+dz)


def test_welded_meshes():
    for name in ("panel","base","lid","insert","shield","jaw","gauge"):
        mesh = trimesh.load_mesh(out/f"{name}.stl",process=False)
        # Original analyze.py weld: collapse the triangle soup on a 1e-4 mm grid.
        mesh.merge_vertices(digits_vertex=4)
        assert mesh.body_count == 1 and mesh.is_volume, name


def test_coupon_boundaries():
    for sign in (-1,1):
        assert not inside("jaw",sign*73.24,4,9)
        assert inside("jaw",sign*73.26,4,9)
    assert inside("shield",35,7.99,.6)
    assert not inside("shield",35,8.01,.6)
    assert not inside("shield",35,52.44,.6)
    assert inside("shield",35,52.46,.6)
    assert inside("shield",35,6,1.19)
    assert not inside("shield",35,6,1.21)


def test_j_driver_and_horizontal_insert():
    assert not inside("base",78.83,69.9,84)
    assert inside("base",83.4,69.9,84)
    assert not inside("insert",-8,-1.81,8.4)
    assert inside("insert",-8,-1.79,8.4)
