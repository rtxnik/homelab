"""Render the CAD export. Coloured details are illustrative, not machining datums."""
import numpy as np
import trimesh
from build123d import import_step
from details import block, disc, grouped, screw, DARK, EDGE, LIGHT, INK
from rack10 import ROOT

green = (20,222,165,255)
amber = (250,129,42,255)


def cosmetics():
    for x in (-24.5,48.5):
        for z in (90.15,100.55,110.95,121.35):
            yield DARK, block([70,1,9.5],[x,-3.6,z])
            yield EDGE, block([43,.7,1.3],[x-1,-4.45,z+2.3])
            yield EDGE, block([43,.7,1.3],[x-1,-4.45,z-.4])
            yield EDGE, block([43,.7,1.3],[x-1,-4.45,z-3.1])
            yield LIGHT, block([4,.9,7],[x+29,-4.7,z])
            yield green, block([1.8,.8,5.5],[x-30,-4.7,z])
    yield LIGHT,disc(-81,-4,116,7.3,2)
    yield INK,disc(-81,-5.1,116,6,.5)
    yield amber,disc(-81,-5.5,116,5,.4)
    yield DARK,disc(-81,-5.8,116,4.1,.4)
    for x in (-72,-81,-90):
        yield green if x>-90 else amber,disc(x,-4,99,1.7,1)
    for sign in (-1,1):
        for z in (5.9,37.7,94.8,126.6):
            yield from screw(sign*118.26,-4,z)
        for z in (16.1,116.5):
            yield from screw(sign*98.5,-4,z,.6)
    for x in (-35,30):
        yield DARK,disc(x,231,95,10,12)
        for i in range(7):
            fan = block([9,3,20],[x+3,230,112])
            fan.apply_transform(trimesh.transformations.rotation_matrix(i*2*np.pi/7,[0,1,0],[x,230,95]))
            yield DARK,fan
    for x in range(-45,18,5):
        yield EDGE,block([1.8,68,25],[x,163,23.5])
    for x in (30,40,50,60):
        yield INK,block([4,130,30],[x,151,26])


def server(item):
    z = item["bottom"]+(item["mm"]-132.5)/2
    colors = {"panel":[58,66,77,255], "base":[50,58,67,255], "rear":[50,58,67,255], "deck":[65,74,84,255], "bridge":[65,74,84,255], "lid":[76,84,95,255],
              "X10SDV":[25,105,90,255], "HBA":[22,109,94,255], "bezel":INK, "MB038SP":LIGHT}
    system = import_step(ROOT/"out/x10sdv/system.step")
    for part in system.children:
        if part.label in ("cooler","memory","cables"):
            continue  # Replace conservative keep-outs by fins and DIMMs for display.
        v,f = part.tessellate(.12,.65)
        mesh = trimesh.Trimesh([tuple(p) for p in v],f)
        yield part.label,mesh.apply_translation([0,0,z]),list(colors.get(part.label,DARK))
    for mesh,color in grouped(cosmetics()):
        yield "hardware",mesh.apply_translation([0,0,z]),color
