"""Display details, in mm. Only the GLB carries the verified rack geometry."""
import numpy as np
import trimesh
from rack10 import T2, holes

DARK = (38, 41, 47, 255)
EDGE = (83, 88, 96, 255)
LIGHT = (208, 212, 218, 255)
INK = (15, 18, 22, 255)


def block(size, center):
    return trimesh.creation.box(size).apply_translation(center)


def disc(x, y, z, radius, length, sides=20):
    mesh = trimesh.creation.cylinder(radius, length, sections=sides)
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))
    return mesh.apply_translation([x, y, z])


def screw(x, y, z, scale=1):
    yield EDGE, disc(x, y-.35, z, 5*scale, .7)
    yield LIGHT, disc(x, y-1, z, 4.3*scale, 1.4)
    yield INK, disc(x, y-1.8, z, 1.8*scale, .3, 6)


def frame():
    # Exterior trim, black gasket lines, countersinks and light-catching edges.
    top, depth = T2["height"], T2["depth"]
    bottom = T2["foot"]
    for sign in (-1, 1):
        x = sign * T2["width"]/2
        for y in [0, depth-10]:
            yield EDGE, block([.7, 10, top-bottom], [x, y+5, (top+bottom)/2])
            yield LIGHT, block([.9, 10, top-bottom], [x-sign*1.6, y+5, (top+bottom)/2])
        for y in (0, depth):
            offset = -.15 if y == 0 else .15
            for dx, color in [(1.6, EDGE), (3, LIGHT), (33.7, EDGE)]:
                yield color, block([.55, .2, top-bottom], [x-sign*dx, y+offset, (top+bottom)/2])
            for z in holes():
                yield EDGE, disc(sign*T2["spacing"]/2, y+offset, z, 3.1, .2, 12)
                yield INK, disc(sign*T2["spacing"]/2, y+2*offset, z, 2.5, .2, 12)
        for dx, z in [(16, bottom+6), (16, top-7), (7, top-17)]:
            yield from screw(x-sign*dx, 0, z, .82)
        for z in (bottom+8, top-8):
            yield DARK, block([2, depth-20, 10], [x, depth/2, z])
            yield EDGE, block([2.2, depth-20, .9], [x, depth/2, z+4])
        for y in (12, depth-12):
            yield DARK, block([1, 4, top-bottom-20], [x, y, (top+bottom)/2])
        # Recessed lips and fasteners on the cross member.
        yield EDGE, block([.9, .6, 30], [sign*106, -.3, top-15])
        yield from screw(sign*99, 0, top-15, .72)
    for z in (top-30, top-1):
        yield EDGE, block([212, 1, 1], [0, -.5, z])


def honeycomb(z):
    # Hexagonal cells share their outer boundary. Leave the centres open.
    angles = np.arange(6)*np.pi/3
    ring = np.array([np.cos(angles), np.sin(angles)]).T
    vertices = [[x, y, z+dz] for y in (0, -2) for r in (4, 3.05) for x, dz in ring*r]
    faces = []
    for i in range(6):
        j = (i+1)%6
        for a,b in [(0,6),(6,18),(18,12)]:
            faces.extend([[a+i,a+j,b+j],[a+i,b+j,b+i]])
    centres = [[6*x,0,6.9282*(k+(x%2)/2)] for x in range(-16,17)
               for k in range(-2,3-(x%2))]
    v = np.array(vertices)[None,:,:] + np.array(centres)[:,None,:]
    f = np.array(faces)[None,:,:] + np.arange(len(centres))[:,None,None]*24
    return trimesh.Trimesh(v.reshape(-1,3), f.reshape(-1,3), process=False)


def equipment(item):
    kind = item["kind"]
    h = item["mm"]-1
    z = item["bottom"]+item["mm"]/2
    if kind == "case":
        d = item["depth"]
        yield EDGE, block([item["width"], d, h], [0, d/2, z])
    if kind == "shelf":
        base = z-h/2+1
        for i in range(-13,14):
            yield DARK, block([4.2, 254, 2], [i*7.7, 127, base])
        for y in (5, 86, 168, 249):
            yield DARK, block([208, 10, 2], [0, y, base])
        for sign in (-1,1):
            yield DARK, block([3, 254, min(h,18)], [sign*103, 127, base+min(h,18)/2-1])
            yield DARK, block([24, 2, h], [sign*115, -1, z])
    elif kind == "vent":
        scale = min(1, h/40)
        grille = honeycomb(0)
        grille.apply_scale([1, 1, scale])
        yield DARK, grille.apply_translation([0, 0, z])
        for sign in (-1,1):
            yield DARK, block([27,2,h], [sign*113.5,-1,z])
            yield DARK, block([200,2,h/2-15*scale], [0,-1,z+sign*(h/4+7.5*scale)])
    else:
        yield DARK, block([254,2,h], [0,-1,z])
    if kind == "patch":
        for i in range(12):
            x = (i-5.5)*17
            yield EDGE, block([15,1,15], [x,-2.5,z])
            yield INK, block([13,1,13], [x,-3.5,z])
            yield LIGHT, block([4,.5,1], [x,-2.5,z+9])
    for sign in (-1,1):
        for offset in ([0] if h<30 else [6.35-item["mm"]/2,item["mm"]/2-6.35]):
            yield from screw(sign*T2["spacing"]/2, -2, z+offset)


def grouped(items):
    groups = {}
    for color, mesh in items:
        groups.setdefault(color, []).append(mesh)
    for color, shapes in groups.items():
        yield trimesh.util.concatenate(shapes), list(color)
