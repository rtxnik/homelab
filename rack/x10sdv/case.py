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
m3 = round(3.4+c["fit"]["CLR-METAL"], 2)
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
dims = []
source = "rack/TASK.md sections 1-4 and 6, decisions in docs/research.md"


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


def spec(name, size, contacts=None):
    check(name, "size", **dict(zip("xyz",size)))
    text = f'step = "{name}.step"\n'
    for row in dims:
        text += "\n[[dim]]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k,v in row.items())
    dims.clear()
    if contacts is not None:
        text += "\n[assembly]\nmin_gap = 0.2\ntouch = " + json.dumps(contacts) + "\n"
    if name == "base":
        from supports import exceptions as base_exceptions
        text += base_exceptions()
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


def sinks(points, t):
    cutters = []
    for i,(x,y) in enumerate(points):
        h = (c["sink"]-m3)/2
        cutters += [drill(x,y,-1,m3,t+2), Pos(x,y,t-h)*Solid.make_cone(m3/2,c["sink"]/2+1,h+1)]
        hole(f"M3-{i}", "Z", [x,y,1], m3,t-h)
        check(f"flush-{i}", "cone", at=[x,y,t-h/2],axis="Z",d_large=c["sink"],half_angle_deg=45)
    return cutters


def grille(x0,y0,w,h,t,pitch,d):
    # Flush webs sit on the build plate. Stagger alternate rows.
    cuts = [box(x0,y0,1.6,w,h,t)]
    for i,y in enumerate(range(5,h-2,pitch)):
        for x in range(4+4*(i%2),w-3,8):
            cuts.append(drill(x+x0,y+y0,-1,d,4))
    return cuts


def cover():
    t = c["lid_depth"]
    body = box(-B,0,0,W,D,t)
    body = body.chamfer(.5,None,body.edges().filter_by(Axis.Z))
    cuts = sinks(lid,t) + grille(-60,93,90,120,t,8,5.2)
    emit("lid",body.cut(*cuts),(W,D,t))


def front():
    w,h,t = c["face_width"],c["face_height"],c["face_depth"]
    body = box(-w/2,0,0,w,h,t)
    body = body.chamfer(.5,None,body.edges().filter_by(Axis.Z))
    cuts = sinks(panel,t)
    bw,bh,bottom = c["bezel"]
    cuts.append(box(dock-bw/2,bottom,-1,bw,bh,t+2))
    for x,y in product([-rack["spacing"]/2,rack["spacing"]/2],c["ear_z"]):
        slot = box(x-1.5,y-3.5,-1,3,7,t+2)
        cuts.append(slot.fuse(*(drill(x+s,y,-1,7,t+2) for s in [-1.5,1.5])))
    for i,(x,y,d) in enumerate([(81,116,12.8),(81,88,2.6),*[(x,99,4) for x in (72,81,90)]]):
        cuts.append(drill(x,y,-1,d,t+2))
        hole(f"controls-{i}","Z",[x,y,2],d,t,"assumed: 12 mm switch and nominal 3.2 LED fit, vertical allowance")
    cuts += grille(-95,8,190,64,t,7,5)
    emit("panel",body.cut(*cuts),(w,h,t))


def base():
    shell = box(-B,0,0,W,D,H).cut(box(-B+T,-1,T,W-2*T,D-T+1,H))
    additions, cuts = [], []
    top = c["pcb_top"]-1.6
    for label,(x,y) in zip("CFHJ",c["board"]):
        additions.append(drill(x,y,T-.2,post,top-T+.2))
        cuts.append(drill(x,y,top-deep,pilot,deep+1))
        hole(label,"Z",[x,y,top-2],pilot,deep)
    check("board-datum","height",z=top)
    for i,(x,y) in enumerate(lid):
        additions.append(drill(x,y,H-10,post,10))
        cuts.append(drill(x,y,H-deep,pilot,deep+1))
        hole(f"lid-{i}","Z",[x,y,H-1],pilot,deep)
    for i,(x,z) in enumerate(panel):
        additions.append(box(x-5,0,z-7,10,10,14))
        cuts.append(drill(x,-1,z,pilot,deep+1,Y))
        hole(f"panel-{i}","Y",[x,3,z],pilot,deep)
    for s in (-1,1):
        edge = dock+s*jaw
        left = edge-2 if s<0 else edge
        # Support the metal cage along both edges, preserving a clear centre.
        start,end = (-B+T-.2,edge+3) if s<0 else (edge-3,B-T+.2)
        additions.extend([box(start,0,floor-3,end-start,148,3),
                          box(left,0,floor-.2,c["jaw_wall"],148,26.2)])
        for i,(y,z) in enumerate(product(c["dock_y"],zs)):
            cuts.append(drill(left-1,y,z,3.2,4,X))
            cb = c["counterbore"]
            cuts.append(drill(left-1 if s<0 else edge+2-cb,y,z,6,1+cb,X))
            cuts.append(teardrop(s*(B-T/2)-3,y,z,c["access"],6))
            hole(f"service-{s}-{i}","X",[s*(B-T/2),y,z],c["access"],T)
            hole(f"jaw-{s}-{i}","X",[edge+s*.5,y,z],3.2,2-cb)
            hole(f"seat-{s}-{i}","X",[edge+s*1.5,y,z],6,cb)
        for y,z in product(range(16,220,34),(42,62)):
            cuts.append(box(s*(B-T/2)-3,y,z-2.25,6,28,4.5))
    # Reach J from above before installing the drive cage.
    jx,jy = c["board"][3]
    cuts.append(drill(jx,jy,floor-4,9,5))
    hole("J-driver","Z",[jx,jy,floor-1],9,3)
    x,z,w,h = (c[k] for k in ("io_window_x_offset","io_bottom","io_width","io_height"))
    cuts += [box(x,D-T-1,z,w,T+2,h),box(-76.9,D-T-.1,z-3,164.9,T-c["rim"]+.1,h+6),
             box(88,D-T-1,15,12,T+2,40), box(-90.1,D-T-1,9,13.2,T+2,79)]
    # Tongue seat just outside the PCB footprint, plus top clamp pilot.
    additions += [box(-93,229,84,18,9,4),box(-94,232,3,8,6,8)]
    cuts += [drill(-83.5,233,81,2.8,9),box(-91,234,11-c["tab_depth"],4,2.5,5)]
    hole("PCIe","Z",[-83.5,233,86],2.8,4)
    for a in c["fans"]:
        for dx,dz in [(0,0),*product([-25,25],repeat=2)]:
            d = c["fan_d"] if dx==0 else 4.6
            x,z = a+dx,c["fan_height"]+dz
            cuts.append(drill(x,D-4,z,d,5,Y))
            hole(f"fan-{x}-{z}","Y",[x,D-1,z],d,T)
    emit("base",shell.fuse(*additions).cut(*cuts).clean(),(W,D,H))


if __name__ == "__main__":
    {"base":base,"lid":cover,"panel":front}[sys.argv[1]]()
