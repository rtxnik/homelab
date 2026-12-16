"""Assembly and print checks on exported, millimetre geometry."""
from itertools import product
from test_exports import geometry, inside, out, system_parts, pilot_d, config
import numpy as np
import trimesh


def test_base_carries_the_deck_and_lid_without_floating_mounts():
    # A slice below each loaded joint must be solid all the way down to the pan.
    for sign in (-1, 1):
        for y in (18, 120, 230):
            assert all(inside("base", sign*96, y, z) for z in (3.9, 55, 115))
        for y in (33.5, 150):
            height = 88 if sign<0 and y==150 else 81.4
            # Probe both sides of each insert pilot and the solid fourth foot.
            for x in ((-96,) if height==88 else (sign*91,sign*97)):
                assert all(inside("base", x, y, z) for z in (3.9, 55, height-.01))
                assert not inside("base", x, y, height+.01)
    # The former 46.75 mm projection is on the separate, bed-flat deck.
    assert not inside("base", 68, 72, 83)
    assert inside("base", 0, 50, 3.99)
    assert not inside("base", 0, 50, 4.01)
    assert inside("base", 100.01, 50, 30)
    assert not inside("base", 99.99, 50, 30)


def test_inside_corners_spread_load_into_the_floor():
    for sign in (-1,1):
        # R2 along the inner floor beside the wall, the stiffener and the deck foot.
        for x,y in ((100,190),(94,120),(94 if sign<0 else 89,70)):
            assert inside("base", sign*(x-.4), y, 4.4)
            assert not inside("base", sign*(x-1), y, 5)


def test_horizontal_bolts_and_nut_access():
    for sign in (-1,1):
        for y, direction, zs in [(0,1,(16.1,116.5)), (237,-1,(16.1,112.1))]:
            for z in zs:
                x = sign*98.5
                # A nut enters from the inside with its flats parallel to the bed.
                mid = y + direction*5.5
                assert not inside("base", x, mid, z+2.8)
                assert inside("base", x, mid, z+4.3)
                assert not inside("base", sign*93.7, mid, z+2)
                assert inside("base", sign*102, mid, z)
                assert inside("base", x, y+3.9*direction, z+2.8)
                for depth in (1, 8.9):
                    assert not inside("base", x, y+direction*depth, z)


def test_deck_is_a_bed_flat_part_with_real_bearing_ribs():
    deck = trimesh.load_mesh(out/"deck.stl")
    assert np.isclose(deck.bounds[0,2], 0)
    assert np.allclose(deck.extents, [199,162,32.6])
    for x,y in [(-94,33.5),(94,33.5),(94,150)]:
        assert not inside("deck", x,y,2)
        assert inside("deck", x+2.2,y,2)
    for y in (42,70,100,142):
        for x in (89,92,95):
            assert inside("deck", x,y,17.59)
            assert inside("deck", x,y,0.01)
    assert inside("deck",-95,42,11)
    assert inside("deck",-74,42,11)
    for x in (-61,84.99):
        assert inside("deck", x,60,3.59)
        assert not inside("deck", x,60,3.61)


def test_pcie_tongue_clears_the_board_and_fits_below_it():
    # Nominal 10.2 mm low-profile tab with room for lateral adjustment.
    for x in (-89.335,-79.135):
        assert not inside("base", x,236,4.7)
        assert inside("base", x,236,4.5)
        assert inside("base", x,234,7.79)
        assert not inside("base", x,234,7.81)


def test_flat_back_uses_the_c_datum_for_both_shield_axes():
    # Intel microATX 1.2 figs 3-4, B to C = 45.72, B to opening = 53.24.
    # Inner face on the bed, print X reversed relative to installed X.
    for x in (-71.12,87.61):
        assert not inside("rear", -x,28,0.6)
    for x in (-71.14,87.63):
        assert inside("rear", -x,28,0.6)
    for edge,sign in [(7.14,-1),(51.59,1)]:
        assert inside("rear",0,edge+sign*.01,1.19)
        assert not inside("rear",0,edge-sign*.01,1.19)
        assert not inside("rear",0,edge+sign*2.54,1.21)
    assert inside("rear", 92.8,80,3.5)
    assert not inside("rear",92.8,80,6.2)


def test_grilles_and_rack_face_have_continuous_webs():
    # Probe a complete ligament between adjacent through holes.
    for name,x,y,t,radius in (("lid",-56,98,3.6,3),("panel",-88,13,4,2.9)):
        for z in (.01,t-.01):
            assert not inside(name,x+radius-.01,y,z)
            assert inside(name,x+radius+.01,y,z)
            assert inside(name,x+8-radius-.01,y,z)
            assert not inside(name,x+8-radius+.01,y,z)
    for sign in (-1,1):
        assert inside("panel",sign*94,16,3.95)
    for x,z in product((-61.75,85.75),(84.1,127.5)):
        assert not inside("panel",x,z,2)


def test_installed_interfaces_and_harness_space():
    parts = system_parts()
    assert {"base","deck","bridge","rear","panel","lid","cables"} <= set(parts)
    assert np.isclose(parts["deck"].bounding_box().min.Z,81.4)
    assert np.isclose(parts["rear"].bounding_box().min.Y,237)
    for a,b,minimum in [("MB038SP","lid",1.5),("HBA","deck",1.5),
                        ("bridge","MB038SP",1.5),
                        ("panel","lid",.5),("bezel","panel",.5),
                        ("cables","lid",1.5),("cables","fan-35",35)]:
        assert parts[a].distance_to(parts[b]) >= minimum-1e-5, (a,b)


def test_kit_reproduces_the_new_interfaces():
    for name,width in (("jaw",152.5),("gauge",146),("shield",200),("strap",102)):
        assert np.isclose(geometry(name).bounding_box().size.X,width)
    for x,d in [(-25,pilot_d-.2),(-5,pilot_d),(15,pilot_d+.2)]:
        assert inside("insert", x+d/2+.01,18,7)
        assert not inside("insert", x+d/2-.01,18,7)
    assert not inside("insert",35,5.4,12.8)
    assert inside("insert",35,3.9,12.8)
    for x,t in [(10,4),(30,3.6),(50,3)]:
        assert inside("strap",x+3.3,10,t-.3)
        assert not inside("strap",x+3.3,10,t-.1)


def check_cantilever(height, length):
    # Warm continuous load and the effective modulus are documented in assembly.md.
    load = config["load"]
    force = load["cage_kg"]*9.81
    width,modulus = load["two_skins_mm"],load["effective_modulus_mpa"]
    assert force >= 1.7*9.81 and width <= 4 and modulus <= 500
    assert 6*force*length/(width*height**2) <= load["along_mpa"] <= 2.5
    assert 1.5*force/(width*height) <= load["across_mpa"] <= 1
    assert 4*force*length**3/(modulus*width*height**3) <= load["tip_limit_mm"] <= .3


def test_one_rib_screen_uses_only_two_printed_webs():
    length = config["load"]["one_rib_arm_mm"]
    assert length >= 45
    # Read the cross section of the right rib from the export.
    mesh = trimesh.load_mesh(out/"deck.stl")
    points = mesh.section(plane_normal=[1,0,0], plane_origin=[92,0,0]).vertices
    for y in (42,70,100,142):
        edge = points[(np.abs(points[:,1]-y)<4.01) & (points[:,2]>4)]
        height = np.max(edge[:,2])
        assert np.ptp(edge[np.isclose(edge[:,2],height),1]) >= 7.99
        check_cantilever(height,length)


def test_rear_clamp_spreads_load_beyond_the_flange_slot():
    # The tower must not be supported only by the two thin webs of the port cutout.
    for x in (75,100.2):
        assert inside("rear",x,80,10)
        assert inside("rear",x,80,1)
    for x in (77.6,97.9):
        assert not inside("rear",x,84.85,1)


def test_insert_walls_on_every_post_and_at_both_depths():
    posts = [(x,y,9.35) for x,y in [(-78.65,224.84),(78.83,201.98),(-78.65,69.90),(78.83,69.90)]]
    posts += [(x,y,81.4) for x,y in [(-94,33.5),(94,33.5),(94,150)]]
    posts += [(x,y,128.4) for x,y in product((-99,99),(18,120,230))]
    for x,y,top in posts:
        # The inscribed boss must include 2.50 mm of material outside the pilot.
        radius = pilot_d/2+2.499
        for z in (top-.01,top-config["insert_length"]-1.49):
            for a in np.arange(0,360,45)*np.pi/180:
                assert inside("base",x+radius*np.cos(a),y+radius*np.sin(a),z), (x,y,z,a)


def test_shield_sample_includes_the_same_bracket_and_window():
    for name in ("shield","rear"):
        for x,y,z in [(92.8,81,6.2),(90,85,.4),(0,29,.5),(83,45,1)]:
            assert not inside(name,x,y,z)
        for x,y,z in [(92.8,81,3.9),(90,83,.4),(0,6,.5),(92,45,1)]:
            assert inside(name,x,y,z)


def test_steel_bridge_bolts_and_full_thickness_wall():
    for y in (145,155):
        assert inside("base",-100.01,y,112)
        assert not inside("base",-104,y,102.1)
        assert inside("base",-103.9,y,105.3)
        assert not inside("bridge",-91,y,18)
        assert inside("bridge",-91,y,10.7)
        assert not inside("bridge",-97,y,14.1)
    # No slender open-ended fork at the load-bearing end.
    assert inside("bridge",-98,150,15)
    assert inside("base",-97,150,87.95)


def test_bridge_and_deck_share_one_plane_without_overlap():
    from build123d import Pos
    bridge = Pos(0,0,88)*geometry("bridge")
    deck = Pos(0,0,81.4)*geometry("deck")
    assert bridge.distance_to(deck)<1e-5
    assert not bridge.intersect(deck)


def test_deck_outer_roots_and_bridge_adjustment():
    for x,sign in [(-64.25,-1),(88.25,1)]:
        assert inside("deck",x+sign*.4,30,4)
        assert not inside("deck",x+sign*1.2,30,4.8)
    # Seat the bridge on the wall without twisting the tray or loading its screws.
    assert not inside("bridge",-66.5+2.65,150,10)
    assert not inside("bridge",-66.5-2.65,150,10)
    assert inside("bridge",-66.5,152.11,10)


def test_post_shoulder_clears_the_board_underside():
    for x,y in [(-78.65,224.84),(78.83,201.98),(-78.65,69.9),(78.83,69.9)]:
        assert inside("base",x+5.9,y,7)
        assert inside("base",x+4.99,y,9.34)
        assert not inside("base",x+5.01,y,9.34)


def test_lid_clearance_includes_self_weight_allowance():
    parts = system_parts()
    gap = parts["lid"].distance_to(parts["MB038SP"])
    # Homogeneous strip under its own weight. This is a sensitivity check only.
    t = geometry("lid").bounding_box().size.Z
    q = 1.08e-6*9.81*t
    sag = 5*q*198**4/(384*500*(t**3/12))
    assert gap >= 1.5+sag+.1
    assert inside("lid",-58,94,3.59)
    assert inside("panel",-90,9,3.99)


def test_crosspiece_section_under_the_whole_cage():
    section = geometry("bridge").bounding_box().size
    arm = config["load"]["bridge_arm_mm"]
    assert section.Y >= 22 and arm >= 34
    check_cantilever(section.Z,arm)


def test_deck_cutouts_and_rear_foot_have_rounded_roots():
    # Two notches up front, one on the right. The left side opens for the HBA.
    for sign,y,side in [(-1,26,-1),(1,26,-1),(1,111,1),(1,129,-1)]:
        assert inside("deck",sign*92.65,y+side*.4,2)
        assert not inside("deck",sign*93.25,y+side,2)
    # The raised foot must reach under the jaw and back to the deck edge.
    for y in (135,138.5,161.9):
        assert inside("deck",-66.5,y,6.59)
    assert inside("deck",-68,133.6,4)
    assert not inside("deck",-68,133,4.6)
