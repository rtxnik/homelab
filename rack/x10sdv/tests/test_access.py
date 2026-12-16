"""Tool and insertion envelopes against the STEP solids in their actual orientation."""
from itertools import product
from build123d import Axis, Face, Plane, Pos, Solid
from test_exports import geometry, system_parts, pilot_d
from math import pi


def cylinder(x,y,z,r,length,axis=(0,0,1)):
    return Solid.make_cylinder(r,length,Plane(origin=(x,y,z),z_dir=axis))


def test_board_and_bracket_can_drop_in_before_the_back():
    base = geometry("base")
    pcb = Pos(-85,65,9.9)*Solid.make_box(170,170,130)
    bracket = Pos(-93.445,236.14,13.4)*Solid.make_box(18.42,.86,130)
    assert base.distance_to(pcb) > .49
    assert base.distance_to(bracket) > .49


def test_vertical_deck_path_and_washer_seats():
    deck = geometry("deck")
    # Sweep the entire outer footprint down to 0.5 above the bearing surfaces.
    underside = deck.faces().sort_by(Axis.Z)[0]
    sweep = Pos(0,0,81.9)*Solid.extrude(Face(underside.outer_wire()),(0,0,130))
    assert geometry("base").distance_to(sweep) >= .499
    for x,y in [(-94,33.5),(94,33.5),(94,150)]:
        # Six millimetre washer and vertical driver shank.
        assert deck.distance_to(cylinder(x,y,3.9,3,60)) > .29


def test_all_eight_side_screws_have_a_straight_tool_path():
    for s,y,h in product((-1,1),(52.35,131.55),(10,21.8)):
        # Include the recessed head and the full traverse to the outside.
        x = 12+s*(73.25+1+.25)
        length = 108-abs(x)
        tool = cylinder(x,y,h+3.6,3,length,(s,0,0))
        assert geometry("deck").distance_to(tool) >= .249
        assert geometry("base").distance_to(Pos(0,0,81.4)*tool) > .9


def test_slide_in_with_the_panel_off():
    # Check the entire feed path, lifting slightly off the two intended contacts.
    cage = Pos(-61,-141,3.85)*Solid.make_box(146,281.6,41.3)
    assert geometry("deck").distance_to(cage) >= .249


def test_switch_nut_led_holders_and_atx_plug_clear_the_rails():
    deck = Pos(0,0,81.4)*geometry("deck")
    barrel = cylinder(-81,0,116,9,32,(0,1,0))
    assert deck.distance_to(barrel) > 1.5
    assert geometry("base").distance_to(barrel) > 1.5
    for x in (-72,-81,-90):
        holder = cylinder(x,0,99,2.5,30,(0,1,0))
        assert deck.distance_to(holder) > 1.5
        assert geometry("base").distance_to(holder) >= .499
    plug = Pos(70,111,23.15)*Solid.make_box(16,34,55)
    assert deck.distance_to(plug) > 1.5
    assert geometry("base").distance_to(plug) > 1.5


def test_offset_pci_flange_can_drop_past_the_rear_column():
    # PCIe fig. 69. Flange starts 3.58 mm beyond the blade and is 18.59 wide.
    swept = Pos(-93.445-3.58,236.14,84)*Solid.make_box(18.59,12.27,70)
    assert geometry("base").distance_to(swept) >= .49
    # The detachable rear can slide onto the flange from the back.
    from build123d import Rot
    rear = Pos(0,237,0)*Rot(Z=180)*Rot(X=90)*geometry("rear")
    lead = Pos(-97.025,236.14,84.2)*Solid.make_box(18.59,30,.86)
    assert rear.distance_to(lead) >= .199


def test_pci_through_bolt_washers_and_driver():
    from build123d import Rot
    system = system_parts()
    rear = Pos(0,237,0)*Rot(Z=180)*Rot(X=90)*geometry("rear")
    def coaxial(h,r,length):
        return cylinder(-92.8,243.2,h,r,length)
    assert rear.distance_to(coaxial(73,1.5,15)) > .39
    assert system["bracket"].distance_to(coaxial(73,1.5,15)) >= .4
    assert rear.distance_to(coaxial(84.86,3.5,.55)) > .29
    assert rear.distance_to(coaxial(85.41,2.75,60)) > .39
    assert rear.distance_to(coaxial(76.99,3,.51)) >= .099


def test_populated_card_and_cooling_clear_the_side_bearings():
    parts = system_parts()
    # PCIe CEM 4.0 draft, figs 66/68/86. Centre -77.08, 1.57 PCB,
    # 14.47 primary, 2.67 solder side. Include a 168 mm card up to Z=85.
    card = Pos(-92.335,66,15.9)*Solid.make_box(18.71,168,69.1)
    sweep = Pos(-92.335,66,15.9)*Solid.make_box(18.71,168,140)
    assert parts["base"].distance_to(sweep) >= 1.5
    for label in ("deck","bridge","MB038SP","lid"):
        assert parts[label].distance_to(card) >= 1.5
    assert parts["HBA"].bounding_box().size.X >= 18.709


def test_bridge_shank_driver_and_nut_access_above_the_board():
    parts = system_parts()
    x = -66.5
    washer = cylinder(x,150,108.2,3,40)
    assert parts["base"].distance_to(washer) > .39
    assert parts["MB038SP"].distance_to(washer) > 1.5
    assert parts["bridge"].distance_to(cylinder(x,150,87,1.5,24)) > .59
    for y in (145,155):
        shank = cylinder(-106,y,102.1,1.5,18,(1,0,0))
        assert parts["base"].distance_to(shank) > .39
        assert parts["bridge"].distance_to(shank) > .39
    nut = cylinder(-66.5,150,72,3.5,9.2)
    for label in ("base","HBA","cooler"):
        assert parts[label].distance_to(nut) >= 1.5


def test_end_nuts_and_m3_shanks_have_continuous_entry_paths():
    base = geometry("base")
    # Envelope enclosing a DIN 934 M3 nut with horizontal flats. Cover the
    # complete slide from the inside of the empty pan into each column.
    for x in (-98.5,98.5):
        for y,direction,levels in [(0,1,(16.1,116.5)),(237,-1,(16.1,112.1))]:
            for z in levels:
                swept = Pos(-101.68 if x<0 else 80,y+direction*5.4-1.2,z-2.75)
                assert base.distance_to(swept*Solid.make_box(21.68,2.4,5.5)) >= .14
                screw = cylinder(x,y-4*direction,z,1.5,13,(0,direction,0))
                assert base.distance_to(screw) > .39


def test_bridge_nut_pockets_keep_a_continuous_outer_skin():
    bridge = geometry("bridge")
    for y,sign in ((145,-1),(155,1)):
        # Top entry with a corner down. Leave more than 2.5 mm to the sides.
        slot = Pos(-92.2,y-2.75,10.9)*Solid.make_box(2.4,5.5,20)
        assert bridge.distance_to(slot) >= .099
        assert bridge.is_inside((-91,y+sign*3,15))
        assert bridge.is_inside((-91,y+sign*5.5,15))


def test_card_plug_and_nut_tool_space():
    parts = system_parts()
    # Trial straight plug stack extending 40 towards the front of the case.
    plug = Pos(-87.4,26,44)*Solid.make_box(13,40,35)
    for name in ("base","deck","bridge","MB038SP"):
        assert parts[name].distance_to(plug) >= 1.5
    # A 10-wide thin spanner reaching the bridge nut from behind the deck.
    path = Pos(-71.5,145,77.9)*Solid.make_box(10,66,2.8)
    for name in ("base","HBA","cooler","deck","fan-35"):
        assert parts[name].distance_to(path) >= .69


def test_insert_tool_fits_alongside_the_walls():
    # A straight 11 mm barrel needs room over the deck pilots for the whole
    # height of the pan. Find the actual axes on the exported seat.
    base = geometry("base")
    pilots = [edge.arc_center for edge in base.edges()
              if edge.is_closed and abs(edge.length-pilot_d*pi)<.001
              and abs(edge.center().Z-81.4)<.001]
    assert len(pilots) == 3
    for point in pilots:
        tool = cylinder(point.X,point.Y,82,5.5,65)
        assert base.distance_to(tool) >= .499


def test_pci_tab_under_the_seated_board_and_tongue_capture():
    # Exclude the C mounting shoulder. The nearby PCB corner extends to Y 235.
    underside = Pos(-85,232,9.35)*Solid.make_box(12,3,1.6)
    base = geometry("base")
    assert base.distance_to(underside) >= 1.5
    # Projection of a nominal blade end, before any adjustment of the card.
    bottom = system_parts()["bracket"].bounding_box().min.Z
    assert base.is_inside((-84,234,bottom+2))
    assert not base.is_inside((-84,236,bottom))


def test_hot_cage_clears_the_bridge_including_width_tolerance():
    # Nominal clearance must survive a further 0.35 mm of side movement
    # and a 0.1 mm increase in cage depth.
    cage = Pos(-61.35,0,85)*Solid.make_box(146.7,140.7,41.3)
    bridge = Pos(0,0,88)*geometry("bridge")
    assert bridge.distance_to(cage) >= 1.5


def test_four_shims_centre_the_cage_without_bending_the_jaws():
    parts = system_parts()
    spacers = [part for name,part in parts.items() if name.startswith("shim-")]
    assert len(spacers) == 4
    for spacer in spacers:
        size = spacer.bounding_box().size
        assert abs(size.X-.25)<.001 and abs(size.Y-12)<.001 and abs(size.Z-24)<.001
        for target in ("MB038SP","deck"):
            assert spacer.distance_to(parts[target])<.001
    for s,y,h in product((-1,1),(52.35,131.55),(95,106.8)):
        screw = cylinder(12+s*72,y,h,1.5,6,(s,0,0))
        assert min(p.distance_to(screw) for p in spacers)>.39
