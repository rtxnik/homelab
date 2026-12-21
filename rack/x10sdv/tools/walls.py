"""Check representative straight extrusion lines in the K2 Plus verification slices."""
from collections import defaultdict
import re

# Slicer centres these STL plates at 175,175. Coordinates in the bed frame.
# Axis of cut, perpendicular cut coordinate, section centres, half width, layer range.
sections = {
    "deck":   ("X", {96:[136],267:[136,164,194,236]}, 4, 6, 23),
    "bridge": ("X", {175:[175]}, 11, 1.2, 19),
    "base":   ("Y", {256.5:[73,277]}, 2, 70, 127)
}


def straight_roads(path, axis, start, stop):
    """Read axis-aligned runs in OrcaSlicer's by-layer, relative extrusion output."""
    across = "Y" if axis=="X" else "X"
    xy = {"X":0,"Y":0}
    z,width,kind = 0,0,""
    with path.open() as lines:
        for line in lines:
            if line.startswith(";Z:"):
                z = float(line[3:])
                if z>stop:
                    return
            elif line.startswith(";WIDTH:"):
                width = float(line[7:])
            elif line.startswith(";TYPE:"):
                kind = line[6:].strip()
            elif line.startswith(("G1 ","G2 ","G3 ")):
                # Track arc endpoints too, but count only straight, positive extrusions.
                before = xy
                move = {k:float(v) for k,v in re.findall(r"([XYE])(-?[.\d]+)",line)}
                xy = {k:move.get(k,before[k]) for k in ("X","Y")}
                if (z<start or not line.startswith("G1 ") or move.get("E",0)<=0 or
                        abs(before[across]-xy[across])>.05):
                    continue
                lo,hi = sorted((before[axis],xy[axis]))
                yield kind,z,width,lo,hi,xy[across]


def check_brim(path):
    """Sample both outside edges at X=175. Zero configured gap can still leave a space."""
    walls,brim = [],[]
    for kind,_,width,lo,hi,y in straight_roads(path,"X",.2,.2):
        if lo<=175<hi:
            if kind=="Outer wall":
                walls.append((y,width))
            elif kind=="Brim":
                brim.append((y,width))
    if len(walls)<2:
        raise ValueError(f"{path.name}: missing wall at brim check")
    for sign in (-1,1):
        edge,w = max((sign*y,width) for y,width in walls)
        inside = min((sign*y-width/2 for y,width in brim if sign*y>edge),default=float("inf"))
        if inside>edge+w/2+.01:
            raise ValueError(f"{path.name}: missing or detached brim at Y={sign*edge}")


def check_sections(name, path):
    """Verify the two 2 mm skins used in the beam estimate and the solid side walls."""
    axis,cuts,radius,start,stop = sections[name]
    rows = defaultdict(list)
    for kind,z,width,lo,hi,pos in straight_roads(path,axis,start,stop):
        if kind not in ("Inner wall","Outer wall"):
            continue
        for station,centres in cuts.items():
            if lo<=station<hi:
                for centre in centres:
                    offset = pos-centre
                    if abs(offset)<radius:
                        rows[station,centre,round(z*5)].append((offset,width))
    for station,centres in cuts.items():
        for centre in centres:
            for layer in range(round(start*5),round(stop*5)+1):
                beads = rows[station,centre,layer]
                for sign in (-1,1):
                    # Start at the outer surface, counting only touching roads.
                    edge = radius
                    count = 0
                    for offset,width in sorted(beads,reverse=sign>0):
                        if offset*sign<=0 or offset*sign+width/2 < edge-.01:
                            break
                        edge = offset*sign-width/2
                        count += 1
                    if count < (5 if name=="base" else 6) or radius-edge<2:
                        raise ValueError(f"{name}: thin wall at {station}, {centre}, layer {layer}")
    return len(rows)
