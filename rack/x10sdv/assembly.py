"""Bought-part envelopes and installed configuration. The PCB and cage share the case datums."""
from case import (box, drill, c, W, H, D, T, X, Y, Z, floor, dock, rack, here, out, hole,
                  spec, export_step, import_step, Compound, Pos, Rot, product)
import tomllib
from case import dims

pieces = {}
touch = []


def place(name, shape, contacts=()):
    shape.label = name
    pieces[name] = shape
    touch.extend([[name, other] for other in contacts])


def reference(name, shape, size, rotation=Rot()):
    # Inspect a bought envelope in local coordinates without disturbing assembly datums.
    local = rotation * shape
    local = Pos(0,0,-local.bounding_box().min.Z)*local
    export_step(local,out/f"{name}.step")
    assembly_dims = dims.copy()
    dims.clear()
    spec(name,size)
    dims.extend(assembly_dims)


def assemble():
    place("base", import_step(out/"base.step"))
    place("panel", Rot(X=90)*import_step(out/"panel.step"), ["base"])
    place("lid", Pos(0,0,H)*import_step(out/"lid.step"), ["base","panel"])
    pcb = box(-85,65,9.35,170,170,1.6)
    for key,(x,y) in zip("CFHJ", c["board"]):
        pcb = pcb.cut(drill(x,y,9,3.4,3))
        hole("PCB-"+key,"Z",[x,y,10],3.4,1.6,"TASK 1.1, assumed M3 clearance")
    place("X10SDV",pcb,["base"])
    reference("board",pcb,(170,170,1.6))
    for name, values in tomllib.loads((here/"devices.toml").read_text()).items():
        device = box(*values["origin"],*values["size"])
        reference(name,device,values["size"])
        place(name,device,["X10SDV"])
    cage = box(dock-73,0,floor,146,140.6,41.3)
    for s,y,h in product([-1,1],c["dock_y"],c["dock_offsets"]):
        x = dock+s*73
        cage = cage.cut(drill(x-2 if s>0 else x-1,y,floor+h,3,3,X))
        hole(f"ICY-{s}-{y}-{h}","X",[x-s,y,floor+h],3,2,
             "MB038SP-B drawing, assumed 2 mm visual blind depth only")
    reference("cage",cage,(41.3,140.6,146),Rot(Y=90))
    place("MB038SP",cage,["base"])
    # The flange seats against the front ends of the cage rails at Y = 0.
    place("bezel",box(dock-73.75,-3.15,85.1,147.5,3.15,42.5),["MB038SP","base"])
    place("HBA",box(-81.8,66,14.25,1.6,168,66))
    # Representative tab for the trial pocket. Verify against the actual bracket.
    bracket = box(-90.5,235,11.3,14,1.2,72.7).fuse(box(-90.5,235,8.6,3,1.2,3))
    place("bracket",bracket,["base"])
    reference("bezel",pieces["bezel"],(42.5,3.15,147.5),Rot(Y=90))
    reference("HBA",pieces["HBA"],(1.6,168,66))
    reference("bracket",bracket,(14,75.4,1.2),Rot(X=90))
    for x in c["fans"]:
        fan = box(x-30,222,65,60,15,60).cut(drill(x,221,95,57,17,Y))
        for a,b in product((-25,25),repeat=2):
            fan = fan.cut(drill(x+a,221,95+b,4.6,17,Y))
        if x == c["fans"][0]:
            reference("fan",fan,(60,60,15),Rot(X=90))
        place(f"fan{x}",fan,["base"])
    name = "system"
    export_step(Compound(children=list(pieces.values())),out/f"{name}.step")
    spec(name,(252,247,132.5),touch)


def install():
    # The case bears on an elevated, full-depth metal support in the preceding U.
    import sys
    sys.path.insert(0,str(here.parent/"cad"))
    from rack10 import inventory, placement
    _, item = placement(inventory())
    bottom = item["bottom"] + (item["mm"]-c["face_height"])/2
    frame = import_step(out.parent/"t2.step")
    frame.label = "T2"
    system = Pos(0,0,bottom)*import_step(out/"system.step")
    system.label = "server"
    plate = box(-104,0,bottom-3,208,240,3)
    reference("support",plate,(208,240,3))
    plate.label = "support"
    export_step(Compound(children=[frame,system,plate]),out/"installed.step")
    spec("installed",(rack["width"],rack["depth"]+4,rack["overall"]),
         [["server","T2"],["support","server"]])


if __name__ == "__main__":
    assemble()
    install()
