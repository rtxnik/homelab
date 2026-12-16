"""X right, Y rear, Z up. The panel prints with its inner face on the bed."""
from pathlib import Path
from itertools import product
import json
import sys
import tomllib
from layout import dimensions
from build123d import (Axis, Compound, Plane, Pos, Rot, Solid, Wire, Face, export_step,
                       export_stl, import_step)
import trimesh

here = Path(__file__).resolve().parent
out = here.parent / "out" / "x10sdv"
out.mkdir(parents=True,exist_ok=True)
c = dimensions()
rack = tomllib.loads((here.parent / "t2.toml").read_text())
W, D, H, T = (c[k] for k in ("width", "depth", "height", "wall"))
B = W/2
post, pilot, deep = c["post_d"], c["bore"], c["bore_depth"]
jaw, dock, floor = c["jaw_gap"]/2, c["dock_x"], c["dock_z"]
zs = [floor+v for v in c["dock_offsets"]]
lid = list(product([-c["post_x"],c["post_x"]], c["lid_y"]))
panel = list(product([-c["panel_x"],c["panel_x"]], c["panel_z"]))
m3 = c["screw_clearance_d"]
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
dims = []
source = "rack/TASK.md sections 1-4 and 6, decisions in docs/research.md"
press = (f"assumed: M3 insert OD {c['insert_od']} x {c['insert_length']}, "
         "IF-PRESS per Hyper ABS coupon 2026-12-15, confirm C2")
vertical = "CLR-METAL for vertical holes, Hyper ABS coupon 2026-12-15"
horizontal = "assumed: M3 horizontal, no XY correction per TASK 6.2, check samples D and E"
cage_source = "MB038SP-B drawing rev 1.0, FIT-SLIDE and 1 mm land per decision 010"


def box(x,y,z,w,d,h):
    return Pos(x,y,z)*Solid.make_box(w,d,h)


def drill(x,y,z,d,length,axis=Z):
    return Solid.make_cylinder(d/2, length, Plane(origin=(x,y,z),z_dir=axis))


def check(label, kind, src=source, **fields):
    dims.append(dict(id=label, kind=kind, source=src, **fields))


def hole(label, axis, at, d, length, src=source):
    check(label,"hole",src,at=at,axis=axis,d=d,length=length)


def teardrop(x,y,z,d,length):
    a = d/(8**.5)
    points = [(x,y-a,z+a),(x,y,z+2*a),(x,y+a,z+a),(x,y,z)]
    roof = Solid.extrude(Face(Wire.make_polygon(points)),(length,0,0))
    return drill(x,y,z,d,length,X).fuse(roof)


def nut_cuts(x,y,z,sign,direction):
    # DIN 934 M3, max 5.50 across flats, 2.40 thick. Side-load before fitting the board.
    # A peaked ceiling leaves no flat roof above the nut for supports to fill.
    start = c["nut_web"]
    stop = start + c["pocket"]
    height,bottom = c["nut_roof"],c["nut_bottom"]
    path = ((start,-bottom),(stop,-bottom),(stop,height),
            ((start+stop)/2,height+c["pocket"]/2),(start,height))
    points = [(x+sign*c["nut_end"],y+direction*dy,z+dz) for dy,dz in path]
    slot = Solid.extrude(Face(Wire.make_polygon(points)),(-sign*(c["nut_end"]+7),0,0))
    start = y-1 if direction>0 else y-11
    bolt = Pos(x,start,z)*Rot(Z=90)*teardrop(0,0,0,c["bolt_clearance"],12)
    return slot,bolt


def spec(name, size, contacts=None, src=source):
    check(name, "size", src, **dict(zip("xyz",size)))
    text = f'step = "{name}.step"\n'
    for row in dims:
        text += "\n[[dim]]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k,v in row.items())
    dims.clear()
    if contacts is not None:
        text += "\n[assembly]\nmin_gap = 0.2\ntouch = " + json.dumps(contacts) + "\n"
    if name in ("base","insert"):
        from supports import exceptions as base_exceptions
        text += base_exceptions(c)
    exceptions = here / (name + "-accept.toml")
    if exceptions.exists():
        text += exceptions.read_text()
    (out / f"{name}.toml").write_text(text)


def emit(name, solid, size):
    if not solid.is_valid or len(solid.solids()) != 1:
        raise ValueError(f"{name}: invalid or disconnected")
    export_step(solid,out/f"{name}.step")
    export_stl(solid,out/f"{name}.stl",tolerance=.01,angular_tolerance=.1)
    mesh = trimesh.load_mesh(out/f"{name}.stl")
    if not mesh.is_volume or mesh.body_count != 1:
        raise ValueError(f"{name}: unprintable mesh")
    spec(name,size)


def sinks(points, t, prefix=""):
    cutters = []
    for i,(x,y) in enumerate(points):
        mouth = c["sink_d"]
        h = (mouth-m3)/2
        cutters += [drill(x,y,-1,m3,t+2), Pos(x,y,t-h)*Solid.make_cone(m3/2,mouth/2+1,h+1)]
        hole(f"{prefix}M3-{i}", "Z", [x,y,1], m3,t-h,vertical)
        check(f"{prefix}flush-{i}", "cone", "DIN 7991 head, "+vertical, at=[x,y,t-h/2],axis="Z",d_large=mouth,half_angle_deg=45)
    return cutters


def grille(x0,y0,w,h,t,pitch,d):
    # Full-depth webs remove the internal grille seam. Stagger alternate rows.
    cuts = []
    for i,y in enumerate(range(5,h-2,pitch)):
        for x in range(4+4*(i%2),w-3,8):
            cuts.append(drill(x+x0,y+y0,-1,d,t+2))
    return cuts


def cover():
    t = c["lid_depth"]
    gap = c["fit"]["FIT-FREE"]
    body = box(-B,gap,0,W,D-2*gap,t)
    body = body.chamfer(.5,None,body.edges().filter_by(Axis.Z))
    cuts = sinks(lid,t) + grille(-60,93,90,120,t,8,c["lid_vent"])
    emit("lid",body.cut(*cuts),(W,D-2*gap,t))


def front():
    w,h,t = c["face_width"],c["face_height"],c["face_depth"]
    body = box(-w/2,0,0,w,h,t)
    body = body.chamfer(.5,None,body.edges().filter_by(Axis.Z))
    cuts = sinks(panel,t)
    bw,bh,bottom = c["bezel"]
    cuts.append(rounded(dock-bw/2,bottom,-1,bw,bh,t+2,1.5))
    width,d = c["ear_slot"]
    offset = (width-d)/2
    for x,y in product([-rack["spacing"]/2,rack["spacing"]/2],c["ear_z"]):
        slot = box(x-offset,y-d/2,-1,2*offset,d,t+2)
        cuts.append(slot.fuse(*(drill(x+s,y,-1,d,t+2) for s in [-offset,offset])))
    for i,(x,y,d) in enumerate(c["controls"]):
        cuts.append(drill(x,y,-1,d,t+2))
        hole(f"controls-{i}","Z",[x,y,2],d,t,"assumed: switch, reset and LED per decision 007, "+vertical)
    cuts += grille(-92,8,184,64,t,7,c["front_vent"])
    emit("panel",body.cut(*cuts),(w,h,t))


def rounded(x,y,z,w,d,h,r):
    blank = box(x,y,z,w,d,h)
    return blank.fillet(r,blank.edges().filter_by(Axis.Z))


def back():
    # Inside on the bed. Viewed from the rear, print X is the negative rack X.
    t = c["rear_depth"]
    blank = box(-B,0,0,W,H,t)
    blank = blank.chamfer(.5,None,blank.edges().filter_by(Axis.Z))
    cuts = sinks(product([-c["panel_x"],c["panel_x"]],c["rear_z"]),t)
    x,z,w,h = c["cable_slot"]
    cuts.append(rounded(-x-w,z,-1,w,h,t+2,4))
    for a in c["fans"]:
        pitch = c["fan_pitch"]/2
        for dx,dz in [(0,0),*product((-pitch,pitch),repeat=2)]:
            d = c["fan_d"] if dx==0 else c["fan_clearance_d"]
            x,y = -a+dx,c["fan_height"]+dz
            cuts.append(drill(x,y,-1,d,t+2))
            hole(f"fan-{x}-{y}","Z",[x,y,1],d,t,"TASK 1.5" if dx==0 else "TASK 1.5, "+vertical)
    body = rear_interface(blank,cuts)
    emit("rear",body,(W,H,c["ledge_depth"]))


def rear_interface(blank,cuts):
    # B and the full back share both openings, the clip band and the clamp ledge.
    t = c["rear_depth"]
    x,z,w,h = (c[k] for k in ("io_window_x_offset","io_bottom","io_width","io_height"))
    band,r = c["clip_band"],c["io_corner"]
    cuts += [rounded(-x-w,z,-1,w,h,t+2,r),
             rounded(-x-w-band,z-band,c["rim"],w+2*band,h+2*band,t,r+band)]
    check("latch","height","microATX fig. 4, clip band 0.94 to 1.32",z=c["rim"])
    # Slide the rear panel over the projecting low-profile flange after seating the card.
    center = -c["bracket_x"]
    seat = c["flange_z"]
    bottom = seat-c["ledge_height"]
    x0,width,height = c["flange_slot"]
    tab,low = c["tab_width"],c["slot_bottom"]
    cuts += [rounded(center-tab/2,low,-1,tab,bottom-low,t+2,1.5),
             rounded(x0,seat,-1,width,height,t+2,.5)]
    left = x0+(width-c["ledge_width"])/2
    ledge = box(left,bottom,0,c["ledge_width"],c["ledge_height"],c["ledge_depth"])
    body = blank.fuse(ledge).clean()
    roots = [e for e in body.edges().filter_by(Axis.Y)
             if abs(e.center().Z-t)<.01 and abs(e.length-c["ledge_height"])<.01]
    body = body.fillet(2,roots)
    clamp_x,depth = -c["clamp_x"],t+c["clamp_projection"]
    d = c["bolt_clearance"]
    cuts.append(Pos(clamp_x,bottom-1,depth)*Rot(Z=90)*teardrop(0,0,0,d,c["ledge_height"]+2))
    hole("PCIe","Y",[clamp_x,seat-3,depth],d,c["ledge_height"],
         "assumed: M3 through bolt and nut, check LP flange using sample B")
    return body.cut(*cuts).clean()


def jaw_seats(center,y,z,sign):
    # Preserve a 1 mm land for the supplied M3 x 2.5 screw. Flat head contact,
    # self-supporting crowns and a wider shank clearance for the chained tolerances.
    wall,cb = c["jaw_wall"],c["counterbore"]
    land = wall-cb
    edge = center+sign*jaw
    start = edge-wall if sign<0 else edge
    outer = start-1 if sign<0 else edge+land
    hole(f"jaw-{sign}-{y}-{z}","X",[edge+sign*land/2,y,z],c["bolt_clearance"],land,cage_source)
    hole(f"seat-{sign}-{y}-{z}","X",[edge+sign*(wall-cb/2),y,z],c["jaw_head"],cb,cage_source)
    return (teardrop(start-1,y,z,c["bolt_clearance"],wall+2),teardrop(outer,y,z,c["jaw_head"],cb+1))


def board_post(x,y,diameter=pilot):
    # Keep the flared base below nearby solder joints. Preserve a 2.6 mm ring
    # at the smaller contact face, even before the pilot shrinks in the print.
    seat = c["pcb_seat"]
    lower,upper = c["post_taper"]
    # At the largest valid calibration only the wider comparison sample
    # needs an extra 0.2 of shoulder to keep 2.5 around that trial hole.
    od = max(c["boss_min_d"],diameter+5)
    stem = drill(x,y,T-.2,post,lower-T+.2)
    taper = Pos(x,y,lower)*Solid.make_cone(post/2,od/2,upper-lower)
    return stem.fuse(taper,drill(x,y,upper,od,seat-upper)).clean()


def jaw_root(x,sign,depth):
    # Round only the back of each jaw. A radius inside the track lifts the cage.
    r = 2
    start = x if sign>0 else x-r
    z = c["deck_thickness"]
    return box(start,0,z,r,depth,r).cut(drill(x+sign*r,-1,z+r,2*r,depth+2,Y))


def deck():
    t,depth = c["deck_thickness"],c["deck_depth"]
    half = B-T-c["fit"]["FIT-FREE"]
    body = box(-half,0,0,2*half,depth,t)
    # Keep a bearing strip on both long edges of the cage. Outside that strip,
    # open the entire left side to the populated card and its plug bodies.
    dx,y,w,d,r = c["deck_window"]
    window = rounded(dock+dx,y,-1,w,d,t+2,r)
    reliefs = [window,rounded(-B,c["bay_front"],-1,B+c["bay_cut"],depth,t+2,4)]
    for x,y in c["feet"]:
        reliefs.append(drill(x,y,-1,m3,t+2))
        hole(f"foot-{x}-{y}", "Z", [x,y,t/2],m3,t,vertical)
    # The left rear is already open for the card. Round the three remaining notches.
    inner = c["deck_notch_x"]
    front,start_y,end_y = c["deck_notch_y"]
    for x,start,end in [(-B,-T,front),(inner,-T,front),(inner,start_y,end_y)]:
        reliefs.append(rounded(x,start,-1,B-inner,end-start,t+2,c["floor_radius"]))
    body = body.cut(*reliefs)
    adds, cuts = [], []
    for s,length in zip((-1,1),c["jaw_lengths"]):
        inside = dock+s*jaw
        outside = inside+s*c["jaw_wall"]
        adds.append(box(min(inside,outside),0,0,c["jaw_wall"],length,t+c["jaw_height"]))
        for y in c["ribs"]:
            if s < 0 and y > c["bay_front"]:
                continue
            a,b = sorted([outside,s*half])
            adds.append(box(a,y-c["rib_width"]/2,0,b-a,c["rib_width"],t+c["rib_rise"]))
        for y,offset in product(c["dock_y"],c["dock_offsets"]):
            cuts.extend(jaw_seats(dock,y,round(t+offset,2),s))
    # A through bolt suspends this corner from the short, removable crosspiece.
    x,y = c["bridge_deck_x"],c["bridge_y"]
    pad = c["bridge_z"]-c["bearing"]
    # Tie the bearing into the rear of the left jaw. A short R2 runout
    # spreads the change in floor thickness ahead of the raised seat.
    start,left = c["pad_start"],c["bay_cut"]
    width = dock-jaw-left
    shoulder = box(left,start-2,t,width,2,2).cut(drill(left-1,start-2,t+2,4,width+2,X))
    adds.append(box(left,start,0,width,depth-start,pad).fuse(shoulder))
    cuts.append(drill(x,y,-1,m3,pad+2))
    hole("bridge-through","Z",[x,y,2],m3,round(pad,2),vertical)
    body = body.fuse(*adds).clean()
    # Blend the transverse ribs into the uprights without eating the screw seats.
    edges = [e for e in body.edges().filter_by(Axis.Z)
             if abs(e.length-c["rib_rise"])<.01 and abs(e.center().X)<half-1
             and e.center().Y<c["jaw_lengths"][1]-1]
    body = body.fillet(1.6,edges)
    body = body.fuse(*(jaw_root(dock+s*(jaw+c["jaw_wall"]),s,length)
                       for s,length in zip((-1,1),c["jaw_lengths"]))).clean()
    check("seat-height","height",z=t)
    emit("deck",body.cut(*cuts).clean(),(2*half,depth,t+c["jaw_height"]))


def bridge_sink():
    # Horizontal DIN 7991 seat. The cone itself is 45 degrees to the bed.
    d,mouth = c["bolt_clearance"],c["sink"]
    cone = Solid.make_cone(mouth/2+1,d/2,1+(mouth-d)/2,Plane(origin=(-1,0,0),z_dir=X))
    return cone.fuse(teardrop(-1,0,0,d,T+2))


def bridge():
    # Both end bolts run along the layers into drop-in nuts. A vertical through
    # bolt with washers holds the other end against the raised pad on the deck.
    x,stop = c["bridge_left"],c["bridge_right"]
    b,y = c["bridge_deck_x"],c["bridge_y"]
    d,h = c["bridge_depth"],c["bridge_height"]
    body = box(x,y-d/2,0,stop-x,d,h)
    # Clear the rear corner of the warm metal cage without thinning the
    # full-height beam at either bolt, including the through-bolt washer.
    edges = body.edges().filter_by(Axis.Z)
    front = [e for e in edges if e.center().X>stop-.01 and e.center().Y<y]
    body = body.fillet(c["bridge_relief"],front)
    body = body.fillet(1,[e for e in body.edges().filter_by(Axis.Z)
                          if e.center().X<x+.01 or e.center().Y>y])
    # A short slot lets the bridge pull up to the wall independently.
    slide = c["bridge_adjustment"]
    cuts = [box(b-slide,y-m3/2,-1,2*slide,m3,h+2)]
    for side in (-1,1):
        end = b+side*slide
        cuts.append(drill(end,y,-1,m3,h+2))
        hole(f"deck-{side}","Z",[end,y,h/2],m3,h,vertical)
    a = c["bridge_axis"]
    width = c["nut_width"]
    for station in c["bridge_bolts"]:
        # Hex across flats along Y. The lower corner stops on the floor.
        cuts.append(box(x+c["bridge_nut_web"],station-width/2,c["bridge_nut_floor"],c["pocket"],width,h))
        cuts.append(teardrop(x-1,station,a,c["bolt_clearance"],16))
        hole(f"lock-{station}","X",[x+1,station,a],c["bolt_clearance"],c["bridge_nut_web"],horizontal)
    emit("bridge",body.cut(*cuts).clean(),(round(stop-x,2),d,h))


def side_vent(y):
    # 8 mm openings with a roof rising one layer for every layer of run.
    x = -B-1
    bottom,width,rise = c["vent_size"]
    r,z = width/2,bottom+rise
    yz = [(y-r,bottom),(y+r,bottom),(y+r,z),(y,z+r),(y-r,z)]
    cut = Solid.extrude(Face(Wire.make_polygon([(x,a,b) for a,b in yz])),(W+2,0,0))
    return cut.fillet(2,[e for e in cut.edges().filter_by(Axis.X) if e.center().Z==bottom])


def base():
    rear = c["rear_y"]
    seat = c["bearing"]
    shell = box(-B,0,0,W,rear,T)
    additions, cuts = [], []
    top = c["pcb_seat"]
    for label,(x,y) in zip("CFHJ",c["board"]):
        additions.append(board_post(x,y))
        cuts.append(drill(x,y,top-deep,pilot,deep+1))
        hole(label,"Z",[x,y,top-2],pilot,deep,press+" (TASK 1.1)")
    check("board-datum","height",z=top)
    check("deck-bearing","height",z=seat)
    for s in (-1,1):
        def pier(inner,y,end,h):
            return box(inner if s>0 else -B,y,0,B-inner,end-y,h)
        additions.append(pier(B-T,0,rear,H))
        for inner,start,end in c["wall_posts"]:
            additions.append(pier(inner,start,end,H))
        for start,end in c["plinths"]:
            # The HBA side clears the full component envelope by 1.665 mm.
            inner = c["card_inner"] if s<0 and start>c["bay_front"] else c["plinth_inner"]
            height = c["bridge_z"] if s<0 and start<c["bridge_y"]<end else seat
            if height>seat:
                end = c["bridge_y"]+c["bridge_depth"]/2
            additions.append(pier(inner,start,end,height))
        for y, direction, levels in [(0,1,c["panel_z"]), (rear,-1,c["rear_z"])]:
            for z in levels:
                x = s*c["panel_x"]
                cuts.extend(nut_cuts(x,y,z,s,direction))
                hole(f"bolt-{s}-{y}-{z}","Y",[x,y+2*direction,z],c["bolt_clearance"],c["nut_web"],
                     "DIN 934 M3, horizontal clearance through the outer web")
        for i,(y,z) in enumerate(product(c["dock_y"],zs)):
            cuts.append(teardrop(s*(B-T/2)-3,y,z,c["access"],6))
            hole(f"service-{s}-{i}","X",[s*(B-T/2),y,z],c["access"],T,cage_source)
    for i,(x,y) in enumerate(lid):
        cuts.append(drill(x,y,H-deep,pilot,deep+1))
        hole(f"lid-{i}","Z",[x,y,H-1],pilot,deep,press)
    points = [(*p,seat) for p in c["feet"]]
    for i,(x,y,z) in enumerate(points):
        cuts.append(drill(x,y,z-deep,pilot,deep+1))
        hole(f"deck-{i}","Z",[x,y,z-1],pilot,deep,press)
    for y in c["bridge_bolts"]:
        z = c["bridge_z"]+c["bridge_axis"]
        cuts.append(Pos(-B,y,z)*bridge_sink())
        hole(f"cross-{y}","X",[-B+3,y,z],c["bolt_clearance"],2.8,horizontal)
        check(f"cross-head-{y}","cone",horizontal,at=[-B+.5,y,z],axis="X",d_large=c["sink"],half_angle_deg=45)
    cuts.extend(side_vent(y) for y in c["vents"])
    body = shell.fuse(*additions).clean()
    # Round the pier transitions first so the inside root radius runs continuously.
    edges = [e for e in body.edges().filter_by(Axis.Z)
             if 0 < e.center().Y < rear and e.length > 70]
    body = body.fillet(c["pier_radius"],edges)
    roots = [e for e in body.edges() if abs(e.center().Z-T)<.01 and
             (e.is_closed or (abs(abs(e.center().X)-c["wall_posts"][0][0])<.01 and e.center().Y<c["wall_posts"][0][2]))]
    body = body.fillet(c["floor_radius"],roots)
    outside = [e for e in body.edges().filter_by(Axis.Z) if abs(e.center().X)==B]
    body = body.fillet(c["outside_radius"],outside)
    # The offset LP flange needs a vertical path past the last 2 mm of the post.
    # Leave the lid pilot and at least 2 mm of web over the end nut intact.
    cuts.append(rounded(-97.9,rear-2,77.6,6,4,H-76,.8))
    # Capture the tab below the PCB. Closing the back closes the pocket.
    tab,top = c["tab_width"],c["tab_top"]
    x,width,depth = c["tab_block"]
    body = body.fuse(box(x,rear-depth,0,width,depth,top))
    cuts.append(box(c["bracket_x"]-tab/2,rear-c["tab_recess"],top-c["tab_depth"],tab,3,5))
    emit("base",body.cut(*cuts).clean(),(W,rear,H))


if __name__ == "__main__":
    {"base":base,"deck":deck,"bridge":bridge,"rear":back,"lid":cover,"panel":front}[sys.argv[1]]()
