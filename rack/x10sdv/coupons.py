"""Full-scale test interfaces. Print the loose gauge separately from the jaws."""
from case import (box, drill, hole, check, emit, c, post, pilot, deep, jaw, X,
                  Z, Pos, out, here, spec, Compound, export_step)
from build123d import Text, extrude


def mark(label, x, y, z):
    letters = Text(label, font_size=6, font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    return Pos(x,y,z-.4)*extrude(letters,amount=.6)


def insert():
    plate = box(-15,-9,0,30,18,3)
    boss = drill(5,0,2,post,7.4)
    pad = box(-14,-9,2,12,13,12)
    body = plate.fuse(boss,pad).cut(drill(5,0,9.4-deep,pilot,deep+1),
        drill(-8,-10,8.4,pilot,deep+1,(0,1,0)),mark("C",-8,-2,14))
    hole("front-insert","Y",[-8,-5,8.4],pilot,deep,"assumed: test unmelted clearance horizontally")
    hole("IF-PRESS","Z",[5,0,5],pilot,deep,"assumed: OD 4.6 x 5.7, coupon 2026-12-15")
    check("boss","pin",at=[5,0,6],axis="Z",d=post)
    emit("insert",body,(30,18,14))


def shield():
    # A C-shaped section lets the free end of the real shield extend past the sample.
    height = c["io_height"]
    plate = box(0,0,0,60,60,3)
    body = plate.cut(box(9,8,-1,52,height,5),box(6,5,c["rim"],55,height+6,3),
                     mark("B",3,30,3))
    check("clip","height",z=c["rim"])
    emit("shield",body,(60,60,3))


def jaws():
    width = 2*jaw+4
    pad = box(-width/2,0,0,width,20,3)
    sample = box(-73,0,0,146,14,26)
    for s in (-1,1):
        left = -jaw-2 if s<0 else jaw
        pad = pad.fuse(box(left,0,2,2,20,27))
        for i,z in enumerate(c["dock_offsets"]):
            cb = left-1 if s<0 else left+1
            pad = pad.cut(drill(left-1,10,3+z,3.2,4,X),drill(cb,10,3+z,6,2,X))
            hole(f"A-{s}-{i}","X",[s*(jaw+.5),10,3+z],3.2,1)
            hole(f"seat-{s}-{i}","X",[s*(jaw+1.5),10,3+z],6,1)
    pad = pad.cut(mark("A",0,10,3))
    emit("jaw",pad,(width,20,29))
    # Blind alignment marks represent the thread entrances, never a torque test.
    for s in (-1,1):
        for i,z in enumerate(c["dock_offsets"]):
            sample = sample.cut(drill(-74 if s<0 else 70,7,z,3.2,4,X))
            hole(f"datum-{s}-{i}","X",[s*72,7,z],3.2,3)
    sample = sample.cut(mark("A2",0,7,26))
    emit("gauge",sample,(146,14,26))
    sample = Pos(0,3,3)*sample
    pad.label, sample.label = "jaws", "gauge"
    export_step(Compound(children=[pad,sample]),out/"jaw-fit.step")
    spec("jaw-fit",(width,20,29),[["jaws","gauge"]])


if __name__ == "__main__":
    insert()
    shield()
    jaws()
