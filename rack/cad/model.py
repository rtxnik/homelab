"""Build the purchased T2 reference in local part coordinates, then assemble it."""
from copy import deepcopy
import json
from itertools import product
from build123d import (Align, Box, Compound, Cylinder, Polygon, Pos, Rot, SlotOverall,
                       export_step, extrude)
import trimesh
from rack10 import ROOT, T2 as t, holes, inventory

out = ROOT / "out"
out.mkdir(exist_ok=True)
inventory()
W, D, H = t["width"], t["depth"], t["height"]
P, F, S = t["post_depth"], t["foot"], t["sheet"]
R = (W - t["opening"]) / 2
span = D - 2 * P
parts = {}
children = []
scene = trimesh.Scene()
contacts = []
flat = (Align.CENTER, Align.CENTER, Align.MIN)
nominal = "DeskPi DP-0048 dimensions and assumed detail in t2.toml (reference only)"
assumed = "assumed: T2 universal rail, rack brief 1.4, confirm before fabrication"


def dimension(label, kind, source, **fields):
    row = dict(id=label, kind=kind, source=source, **fields)
    return "\n[[dim]]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in row.items())


def save(name, shape, size, extra=""):
    if not shape.is_valid:
        raise ValueError(name)
    export_step(shape, out / f"{name}.step")
    spec = f'step = "{name}.step"\n' + dimension(name, "size", nominal, **dict(zip("xyz", size)))
    (out / f"{name}.toml").write_text(spec + extra)


def part(name, shape, size, color, checks=""):
    save(name, shape, size, checks)
    vertices, faces = shape.tessellate(0.04, 0.32)
    mesh = trimesh.Trimesh([tuple(v) for v in vertices], faces)
    if not mesh.is_volume:
        raise ValueError(f"{name}: invalid mesh")
    mesh.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=color, metallicFactor=0.65 if color[3] == 255 else 0.05,
        roughnessFactor=0.35, alphaMode="BLEND" if color[3] < 255 else "OPAQUE"))
    parts[name] = shape, mesh


def place(kind, label, loc, touches=()):
    shape, mesh = parts[kind]
    child = loc * deepcopy(shape)
    child.label = label
    children.append(child)
    copy = mesh.copy()
    copy.apply_transform([[loc.wrapped.Transformation().Value(i, j) for j in range(1, 5)]
                          for i in range(1, 4)] + [[0, 0, 0, 1]])
    scene.add_geometry(copy, node_name=label, geom_name=label)
    contacts.extend([label, other] for other in touches)


silver = [193, 198, 206, 255]
black = [43, 47, 54, 255]
rail_x = (t["spacing"] - W + R) / 2
rail = Box(R, H-F, P, align=flat)
ys = [z - (H+F)/2 for z in holes()]
rail = rail.cut(*(Pos(rail_x, y, -1) * Cylinder(t["bore"]/2, P+2, align=flat) for y in ys))
part("rail", rail, (R, H-F, P), silver, "".join(
    dimension(f"hole-{i+1}", "hole", assumed, at=[rail_x, y, P/2], axis="Z", d=t["bore"], length=P)
    for i, y in enumerate(ys)))

bar = t["bar_height"]
part("beam", Box(t["opening"], bar, P, align=flat), (t["opening"], bar, P), silver)
side = t["side"]
panel_h = H - F - 2*S
part("side", Box(span, panel_h, side, align=flat), (span, panel_h, side), [64, 61, 82, 83])
radius = t["foot_radius"]
part("foot", Cylinder(radius, F, align=flat), (radius*2, radius*2, F), black)

lid = Box(W, span, S, align=flat)
slot = extrude(SlotOverall(t["vent_length"], t["vent_width"], rotation=90), amount=S+2)
count = t["vent_count"]
lid = lid.cut(*(Pos((i-(count-1)/2)*t["vent_pitch"], y, -1) * slot
                for i in range(count) for y in (-span/4, span/4)))
part("deck", lid, (W, span, S), black)

a, b = t["handle_length"]/2, t["overall"]-H
m, w = t["handle_wall"], t["handle_width"]
profile = Polygon((-a,0), (-a,m), (-a+b-m,b), (a-b+m,b), (a,m), (a,0),
                  (a-2*m,0), (a-2*m,m), (a-b,b-m), (-a+b,b-m), (-a+2*m,m),
                  (-a+2*m,0), align=None)
part("handle", extrude(profile, amount=w, dir=(0, 0, 1)), (2*a, b, w), black)

faces = ("front", "rear")
sides = ("left", "right")
rails = [f"{f}-{s}" for f, s in product(faces, sides)]
for f, y in zip(faces, [P, D]):
    for s, sign in zip(sides, [-1, 1]):
        x = sign * (W-R)/2
        place("rail", f"{f}-{s}", Pos(x,y,(H+F)/2)*Rot(X=90)*Rot(Y=180 if sign<0 else 0)
              *Pos(0,0,-P if sign<0 else 0))
    place("beam", f"{f}-beam", Pos(0,y,H-bar/2)*Rot(X=90),
          [f"{f}-{s}" for s in sides])

for label, z in [("base", F), ("top", H-S)]:
    place("deck", label, Pos(0,D/2,z), rails+[f"{f}-beam" for f in faces] if label=="top" else rails)
upright = Rot(Z=90)*Rot(X=90)
for s, sign in zip(sides, [-1, 1]):
    place("side", f"side-{s}", Pos(sign*(W-side)/2-side/2,D/2,(H+F)/2)*upright,
          ["base", "top", *[f"{f}-{s}" for f in faces]])
    place("handle", f"handle-{s}", Pos(sign*(W/2-t["handle_inset"])-w/2,D/2,H)*upright, ["top"])
    inset = t["foot_inset"]
    for f,y in zip(faces,[inset,D-inset]):
        place("foot", f"foot-{f}-{s}", Pos(sign*(W/2-inset),y,0), ["base"])

checks = "".join(dimension(f"{f}-{s}-{i+1}", "hole", assumed,
                           at=[x,y,z], axis="Y", d=t["bore"], length=P)
                 for f,y in zip(faces,[P/2,D-P/2])
                 for s,x in zip(sides,[-t["spacing"]/2,t["spacing"]/2])
                 for i,z in enumerate(holes()))
checks += "\n[assembly]\nmin_gap = 0.2\ntouch = " + json.dumps(contacts, indent=2)
save("t2", Compound(children=children), (W,D,t["overall"]), checks)
scene.apply_transform(trimesh.transformations.rotation_matrix(-3.141592653589793/2, [1,0,0]))
scene.apply_scale(0.001)
scene.export(out / "t2.glb")
