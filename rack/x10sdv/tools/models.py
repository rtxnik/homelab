"""Geometry-only K2 Plus plates. Round-trip each build through lib3mf."""
from itertools import combinations
from pathlib import Path
import sys
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from build123d import Mesher

out = Path(__file__).resolve().parents[2]/"out/x10sdv"
# Lower-left corners on the 350 mm plate, in mm. Keep all print axes unchanged.
positions = {"bridge":(156,39),"shield":(75,74),"jaw":(99,181),"gauge":(102,215),
             "insert":(78,243),"strap":(171,243)}
expected = {}


def uid(name):
    return str(uuid5(NAMESPACE_URL, "rtxnik/homelab/rack/x10sdv/"+name))


def on_plate(plate, name, mesh, xy):
    item = plate.model.AddMeshObject()
    item.SetGeometry(mesh.GetVertices(),mesh.GetTriangleIndices())
    item.SetName(name)
    item.SetUUID(uid(name))
    left,bottom,_ = mesh.GetOutbox().MinCoordinate
    shift = plate.wrapper.GetTranslationTransform(xy[0]-left,xy[1]-bottom,0)
    build = plate.model.AddBuildItem(item,shift)
    build.SetUUID(uid(name+"/item"))


def save(plate, name, names):
    path = str(out/f"{name}.3mf")
    plate.model.SetBuildUUID(uid(name+"/build"))
    plate.model.QueryWriter("3mf").WriteToFile(path)
    check = Mesher()
    check.model.QueryReader("3mf").ReadFromFile(path)
    if check.model.GetUnit() != Mesher().model.GetUnit():
        raise ValueError(f"{name}: expected millimetres")
    boxes = {}
    items = check.model.GetBuildItems()
    while items.MoveNext():
        build = items.GetCurrent()
        obj = build.GetObjectResource()
        label = obj.GetName()
        mesh = check.model.GetMeshObjectByID(obj.GetResourceID())
        count, size = expected[label]
        box = build.GetOutbox()
        lo, hi = np.array(box.MinCoordinate), np.array(box.MaxCoordinate)
        if (not mesh.IsManifoldAndOriented() or mesh.GetTriangleCount()!=count or
                not np.allclose(hi-lo,size,atol=.001) or abs(lo[2])>.001 or
                not np.allclose(np.array(build.GetObjectTransform().Fields)[:3],np.eye(3))):
            raise ValueError(f"{name}: {label} changed in 3MF export")
        if np.min(lo[:2])<12 or np.max(hi[:2])>338:
            raise ValueError(f"{name}: missing plate margin")
        boxes[label] = (lo[:2],hi[:2])
    if set(boxes)!=set(names) or len(boxes)!=items.Count():
        raise ValueError(f"{name}: unexpected build objects")
    for (a,b),(c,d) in combinations(boxes.values(),2):
        if not (np.any(c-b>=12) or np.any(a-d>=12)):
            raise ValueError("Keep at least 12 mm between samples")


kit = Mesher()
for name in sys.argv[1:]:
    source = Mesher()
    source.model.QueryReader("stl").ReadFromFile(str(out/f"{name}.stl"))
    objects = source.model.GetMeshObjects()
    if objects.Count()!=1 or not objects.MoveNext():
        raise ValueError(f"{name}: expected a single mesh")
    mesh = objects.GetCurrentMeshObject()
    box = mesh.GetOutbox()
    size = np.subtract(box.MaxCoordinate,box.MinCoordinate)
    expected[name] = mesh.GetTriangleCount(),size
    part = Mesher()
    on_plate(part,name,mesh,(350-size[:2])/2)
    save(part,name,[name])
    if name in positions:
        on_plate(kit,name,mesh,positions[name])
save(kit,"fit-kit",positions)
