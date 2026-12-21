"""Geometry-only K2 Plus plates. Round-trip each build through lib3mf."""
from pathlib import Path
import sys
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from build123d import Mesher

out = Path(__file__).resolve().parents[2]/"out/x10sdv"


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


def save(plate, name, count, size):
    path = str(out/f"{name}.3mf")
    plate.model.SetBuildUUID(uid(name+"/build"))
    plate.model.QueryWriter("3mf").WriteToFile(path)
    check = Mesher()
    check.model.QueryReader("3mf").ReadFromFile(path)
    if check.model.GetUnit() != Mesher().model.GetUnit():
        raise ValueError(f"{name}: expected millimetres")
    items = check.model.GetBuildItems()
    if items.Count()!=1 or not items.MoveNext():
        raise ValueError(f"{name}: expected one build object")
    build = items.GetCurrent()
    obj = build.GetObjectResource()
    mesh = check.model.GetMeshObjectByID(obj.GetResourceID())
    box = build.GetOutbox()
    lo, hi = np.array(box.MinCoordinate), np.array(box.MaxCoordinate)
    if (obj.GetName()!=name or not mesh.IsManifoldAndOriented() or mesh.GetTriangleCount()!=count or
            not np.allclose(hi-lo,size,atol=.001) or abs(lo[2])>.001 or
            not np.allclose(np.array(build.GetObjectTransform().Fields)[:3],np.eye(3))):
        raise ValueError(f"{name}: changed in 3MF export")
    if not np.allclose((lo[:2]+hi[:2])/2,175,atol=.001) or np.min(lo[:2])<12 or np.max(hi[:2])>338:
        raise ValueError(f"{name}: expected centred part with room for a brim")


def export(name):
    source = Mesher()
    source.model.QueryReader("stl").ReadFromFile(str(out/f"{name}.stl"))
    objects = source.model.GetMeshObjects()
    if objects.Count()!=1 or not objects.MoveNext():
        raise ValueError(f"{name}: expected a single mesh")
    mesh = objects.GetCurrentMeshObject()
    box = mesh.GetOutbox()
    size = np.subtract(box.MaxCoordinate,box.MinCoordinate)
    part = Mesher()
    on_plate(part,name,mesh,(350-size[:2])/2)
    save(part,name,mesh.GetTriangleCount(),size)


if __name__=="__main__":
    for name in sys.argv[1:]:
        export(name)
