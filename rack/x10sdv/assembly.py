"""Bought-part envelopes and installed configuration. The PCB and cage share the case datums."""
from case import (box, drill, c, W, H, D, T, X, Y, Z, floor, dock, rack, here, out, hole,
                  spec, export_step, import_step, Compound, Pos, Rot, product)
from copy import deepcopy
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
    assumption = "assumed: OBJ envelope in devices.toml, check actual board and plugs"
    sources = {
        "board":"Mini-ITX C/F/H/J, TASK 1.1",
        "fan":"assumed: 60 x 60 x 15 fan, TASK 1.5 mounting square",
        "cage":"MB038SP-B drawing rev 1.0, FIT-SLIDE",
        "shim":"assumed: captive sheet matching FIT-SLIDE, measure each side before cutting",
        "bezel":"assumed: TASK 1.3 bezel and 3.15 projection, two FIT-FREE interfaces",
        "cables":"assumed: 42 straight plug space behind cage, CLR-AIR",
        "HBA":"assumed: PCIe CEM 4.0 draft figs 66, 68, 86, CLR-AIR to deck",
        "bracket":"assumed: PCIe CEM 4.0 draft fig. 69 LP, trial seat at Z 84",
        "support":"assumed: full-contact metal shelf in U1, decision 006"
    }
    spec(name,size,src=sources.get(name,assumption))
    dims.extend(assembly_dims)


def cage_shims():
    # Only the two screws at a given station retain this sheet. Size its
    # actual thickness after measuring the jaws and the centred metal cage.
    w,h,lift = c["shim_width"],c["shim_height"],c["shim_lift"]
    t = c["fit"]["FIT-SLIDE"]
    metal = box(-t,-w/2,0,t,w,h)
    for z in c["dock_offsets"]:
        metal = metal.cut(drill(-t-1,0,z-lift,c["bolt_clearance"],t+2,X))
    reference("shim",metal,(t,w,h))
    for sign,y in product((-1,1),c["dock_y"]):
        x = dock+sign*c["dock_width"]/2+(t if sign>0 else 0)
        # Independent STEP solids preserve the four distinct part names.
        shim = Pos(x,y,floor+lift)*deepcopy(metal)
        side = "left" if sign<0 else "right"
        place(f"shim-{side}-{y}",shim,["deck","MB038SP"])


def assemble():
    place("base", import_step(out/"base.step"))
    place("deck", Pos(0,0,c["bearing"])*import_step(out/"deck.step"), ["base"])
    place("bridge",Pos(0,0,c["bridge_z"])*import_step(out/"bridge.step"),["base","deck"])
    to_back = Pos(0,c["rear_y"],0)*Rot(Z=180)*Rot(X=90)
    place("rear", to_back*import_step(out/"rear.step"), ["base"])
    place("panel", Rot(X=90)*import_step(out/"panel.step"), ["base","deck"])
    place("lid", Pos(0,0,H)*import_step(out/"lid.step"), ["base","rear"])
    pcb = box(-85,65,c["pcb_seat"],170,170,c["pcb_thickness"])
    for key,(x,y) in zip("CFHJ", c["board"]):
        pcb = pcb.cut(drill(x,y,9,3.4,3))
        hole("PCB-"+key,"Z",[x,y,10],3.4,1.6,"TASK 1.1, assumed M3 clearance")
    place("X10SDV",pcb,["base"])
    reference("board",pcb,(170,170,1.6))
    for name, values in tomllib.loads((here/"devices.toml").read_text()).items():
        device = box(*values["origin"],*values["size"])
        reference(name,device,values["size"])
        place(name,device,["X10SDV"])
    width,depth,height = c["dock_width"],c["dock_depth"],c["dock_height"]
    cage = box(dock-width/2,0,floor,width,depth,height)
    for s,y,h in product([-1,1],c["dock_y"],c["dock_offsets"]):
        x = dock+s*width/2
        cage = cage.cut(drill(x-2 if s>0 else x-1,y,floor+h,3,3,X))
        hole(f"ICY-{s}-{y}-{h}","X",[x-s,y,floor+h],3,2,
             "MB038SP-B drawing, assumed 2 mm visual blind depth only")
    reference("cage",cage,(height,depth,width),Rot(Y=90))
    place("MB038SP",cage,["deck"])
    cage_shims()
    # The flange seats against the front ends of the cage rails at Y = 0.
    bw,bh,lip = c["bezel_size"]
    place("bezel",box(dock-bw/2,-lip,floor-c["bezel_drop"],bw,lip,bh),["MB038SP","deck"])
    # Clearance block for plug bodies. Not a prediction of cable bend radius.
    plugs = box(dock-72,depth,floor+1.6,144,42,38)
    reference("cables",plugs,(144,42,38))
    place("cables",plugs,["MB038SP"])
    envelope = (c["hba_width"],c["hba_depth"],round(c["hba_top"]-c["hba_bottom"],2))
    place("HBA",box(c["hba_left"],c["hba_front"],c["hba_bottom"],*envelope))
    # Trial low-profile outline. Include the flange rather than a flat blade.
    x,top = c["bracket_x"],c["flange_z"]
    t = c["blade_thickness"]
    back = c["rear_y"]-t
    bend = c["bend_y"]
    length,tab = c["blade_body"],c["tongue_width"]
    blade = box(c["blade_left"],back,top+t-length,c["blade_width"],t,length)
    tongue = box(x-tab/2,back,top+t-c["blade_height"],tab,t,c["tongue_height"]+.2)
    flange = box(c["flange_left"],back,top,c["flange_width"],c["flange_depth"]+t/2,t)
    # PCIe CEM 4.0 draft, fig. 69. The slot opens at the side, offset from the blade.
    nx = c["blade_left"]+c["notch_offset"]
    ny = bend+c["notch_depth"]
    width = c["notch_width"]
    notch = drill(nx,ny,top-1,width,3).fuse(box(nx-6,ny-width/2,top-1,6,width,3))
    bracket = blade.fuse(tongue,flange).cut(notch).clean()
    place("bracket",bracket,["rear"])
    reference("bezel",pieces["bezel"],(bh,lip,bw),Rot(Y=90))
    reference("HBA",pieces["HBA"],envelope)
    reference("bracket",bracket,(c["flange_offset"]+c["blade_width"],c["blade_height"],
                                   c["flange_depth"]+t/2),Rot(X=90))
    y,z,r = c["rear_y"]-15,c["fan_height"],c["fan_pitch"]/2
    for x in c["fans"]:
        fan = box(x-30,y,z-30,60,15,60).cut(drill(x,y-1,z,c["fan_d"],17,Y))
        for a,b in product((-r,r),repeat=2):
            fan = fan.cut(drill(x+a,y-1,z+b,c["fan_clearance"],17,Y))
        if x == c["fans"][0]:
            reference("fan",fan,(60,60,15),Rot(X=90))
        place(f"fan{x}",fan,["rear"])
    name = "system"
    export_step(Compound(children=list(pieces.values())),out/f"{name}.step")
    spec(name,(252,252.6,132.5),touch)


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
