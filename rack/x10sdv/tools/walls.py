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


def check_sections(name, path):
    """Verify the two 2 mm skins used in the beam estimate and the solid side walls."""
    axis,cuts,radius,start,stop = sections[name]
    across = "Y" if axis=="X" else "X"
    xy = {"X":0,"Y":0}
    rows = defaultdict(list)
    z,width,kind = 0,0,""
    with path.open() as lines:
        for line in lines:
            if line.startswith(";Z:"):
                z = float(line[3:])
            elif line.startswith(";WIDTH:"):
                width = float(line[7:])
            elif line.startswith(";TYPE:"):
                kind = line[6:].strip()
            elif line.startswith(("G1 ","G2 ","G3 ")):
                # Track arc endpoints too, but count only straight, positive extrusions.
                before = xy
                move = {k:float(v) for k,v in re.findall(r"([XYE])(-?[.\d]+)",line)}
                xy = {k:move.get(k,before[k]) for k in ("X","Y")}
                if (not start<=z<=stop or not line.startswith("G1 ") or
                        move.get("E",0)<=0 or kind not in ("Inner wall","Outer wall") or
                        abs(before[across]-xy[across])>.05):
                    continue
                lo,hi = sorted((before[axis],xy[axis]))
                for station,centres in cuts.items():
                    if lo<=station<hi:
                        for centre in centres:
                            offset = xy[across]-centre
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
