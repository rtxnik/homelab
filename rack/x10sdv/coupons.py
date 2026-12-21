"""Full-scale print checks using the same seat, pocket and bore cutters as the case."""
from build123d import Text, extrude, import_step
from case import (box, drill, hole, check, emit, c, post, pilot, deep, jaw,
                  Pos, Rot, out, spec, Compound, export_step, rear_interface, jaw_seats,
                  teardrop, nut_cuts, sinks, bridge_sink, board_post, T)


def mark(label, x, y, z):
    letters = Text(label, font_size=6, font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    return Pos(x,y,z-.4)*extrude(letters,amount=.6)


def first_layer():
    # Two layers from the smallest contact patch. Keep the through slot and radii.
    beam = import_step(out/"bridge.step")
    x,d = c["bridge_left"],c["bridge_depth"]
    w = round(c["bridge_right"]-x,2)
    height = 2*c["layer"]
    floor = box(x,c["bridge_y"]-d/2,0,w,d,height)
    emit("first-layer",beam & floor,(w,d,height))


def insert():
    # Three vertical press-fit trials and the smallest section of the end column.
    top = c["pcb_seat"]
    body = box(-36,0,0,79,30,T).fuse(box(29.5,0,0,11,16,20),
                                          box(-28,29,0,26,1,T),box(-28,30,0,26,T,20)).clean()
    cuts = [*nut_cuts(35,0,10.1,1,1), mark("D",35,23,T)]
    # E reproduces the side wall, with driver access above the three pilots.
    for x in (-15-c["bridge_pitch"]/2,-15+c["bridge_pitch"]/2):
        z = c["bridge_axis"]
        cuts.append(Pos(x,30,z)*Rot(Z=90)*bridge_sink())
        hole(f"E-{x}","Y",[x,33,z],c["bolt_clearance"],2.8)
    cuts.append(mark("E",4,26,T))
    hole("D","Y",[35,2,10.1],c["bolt_clearance"],c["nut_web"])
    for i,(x,offset) in enumerate([(-25,-.2),(-5,0),(15,.2)],1):
        d = round(pilot+offset,2)
        body = body.fuse(board_post(x,18,d))
        cuts.extend([drill(x,18,top-deep,d,deep+1),mark(f"C{i}",x,5,T)])
        hole(f"C{i}","Z",[x,18,7],d,deep,"Trial vertical pilot around the IF-PRESS target")
        check(f"boss-{i}","pin",at=[x,18,7],axis="Z",d=post)
    roots = [e for e in body.edges() if abs(e.center().Z-T)<.01 and e.is_closed]
    body = body.fillet(2,roots)
    body = body.cut(*cuts).clean()
    emit("insert",body,(79,34,20))
    beam = Pos(c["bridge_y"]-15,34-c["bridge_left"],0)*Rot(Z=90)*import_step(out/"bridge.step")
    body.label,beam.label = "sample","bridge"
    export_step(Compound(children=[body,beam]),out/"bridge-fit.step")
    spec("bridge-fit",(79,72.05,20),[["sample","bridge"]])


def strap():
    # Present one station at a time to the trial column or cooled insert.
    front,lid,rear = c["face_depth"],c["lid_depth"],c["rear_depth"]
    bar = box(0,0,0,102,20,rear).fuse(box(0,0,0,20,20,front),box(20,0,0,20,20,lid)).clean()
    cuts = []
    for x,t,label in [(10,front,f"{front:g}"), (30,lid,"C"), (50,rear,f"{rear:g}")]:
        cuts.extend(sinks([(x,10)],t,prefix=label))
        cuts.append(mark(label,x,16.5,t))
    for x,d,label in [(68,c["switch_d"],"switch"),(82,c["led_d"],"LED"),(94,c["fan_clearance_d"],"fan")]:
        cuts.append(drill(x,10,-1,d,rear+2))
        hole(label,"Z",[x,10,1],d,rear)
    emit("strap",bar.cut(*cuts),(102,20,front))


def shield():
    # Test the whole shield and the adjacent bracket in their true relative position.
    t = c["rear_depth"]
    blank = box(-96,0,0,200,60,t).fuse(box(68,59,0,36,35,t)).clean()
    body = rear_interface(blank,[mark("B",98,36,t)])
    emit("shield",body,(200,94,c["ledge_depth"]))


def jaws():
    wall = c["jaw_wall"]
    width = 2*(jaw+wall)
    t = c["deck_thickness"]
    height = t+c["jaw_height"]
    pad = box(-width/2,0,0,width,20,t)
    span = c["dock_width"]
    sample = box(-span/2,0,0,span,14,26)
    for s in (-1,1):
        left = -width/2 if s<0 else jaw
        pad = pad.fuse(box(left,0,0,wall,20,height))
        for z in c["dock_offsets"]:
            pad = pad.cut(*jaw_seats(0,10,round(t+z,2),s))
    pad = pad.cut(mark("A",0,10,t)).clean()
    emit("jaw",pad,(width,20,height))
    # Blind alignment marks, never threads. Keep the gauge light and open.
    sample = sample.cut(box(-span/2+7,-1,t,span-14,16,26))
    for s in (-1,1):
        for i,z in enumerate(c["dock_offsets"]):
            sample = sample.cut(teardrop(-span/2-1 if s<0 else span/2-3,7,z,3.2,4))
            hole(f"datum-{s}-{i}","X",[s*(span/2-1),7,z],3.2,3)
    sample = sample.cut(mark("A2",0,7,t))
    emit("gauge",sample,(span,14,26))
    sample = Pos(0,3,t)*sample
    pad.label, sample.label = "jaws", "gauge"
    export_step(Compound(children=[pad,sample]),out/"jaw-fit.step")
    spec("jaw-fit",(width,20,height),[["jaws","gauge"]])


if __name__ == "__main__":
    first_layer()
    insert()
    strap()
    shield()
    jaws()
