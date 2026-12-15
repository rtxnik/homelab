"""Offline viewer and GitHub preview from the same millimetre meshes."""
import base64
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import os

os.environ.setdefault("VTK_DEFAULT_OPENGL_WINDOW", "vtkEGLRenderWindow")
os.environ.setdefault("EGL_PLATFORM", "surfaceless")
import numpy as np
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from rack10 import ROOT, T2, inventory
from check import fingerprint

out = ROOT / "out"
layouts = inventory()
objects = []


def add(name, mesh, color, mode="rack"):
    objects.append((name, mesh, color, mode))


def box(name, size, center, color, mode):
    add(name, trimesh.creation.box(size).apply_translation(center), color, mode)


def equipment(item, mode):
    # Visual envelopes only. No mounting claim or STEP export for placeholders.
    name, kind = item["name"], item["kind"]
    h = item["mm"] - 1
    z = item["bottom"] + item["mm"]/2
    dark, trim = [39, 44, 53, 255], [95, 112, 130, 255]
    if kind == "case":
        d = item["depth"]
        box(name, [item["width"], d, h], [0, d/2, z], trim, mode)
    if kind == "shelf":
        box(name, [209, 254, 3], [0, 127, z-h/2+1.5], dark, mode)
        for sign in (-1, 1):
            box(name, [3, 254, h], [sign*103, 127, z], dark, mode)
            box(name, [22, 2, h], [sign*116, -1, z], dark, mode)
    else:
        box(name, [254, 2, h], [0, -1, z], dark, mode)
    if kind in ("vent", "patch"):
        n = 12 if kind == "patch" else 26
        for i in range(n):
            box(name, [13 if n == 12 else 4, 1, min(14, h-3)],
                [(i-(n-1)/2)*200/n, -2.5, z], trim, mode)


def collect():
    rack = trimesh.load_scene(out / "t2.glb")
    for name in rack.graph.nodes_geometry:
        matrix, geometry = rack.graph[name]
        mesh = rack.geometry[geometry].copy().apply_transform(matrix)
        mesh.apply_scale(1000)
        mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1,0,0]))
        add(name, mesh, mesh.visual.material.baseColorFactor.tolist())
    # Cosmetic only. A shallow socket represents each visible frame screw.
    for sign in (-1, 1):
        x = sign * (T2["width"] / 2 - 16)
        for z in (T2["foot"] + 6, T2["height"] - 7):
            for y, direction in [(0, -1), (T2["depth"], 1)]:
                for r, h, c in [(4, .25, 105), (3.4, .5, 222), (1.5, .7, 54)]:
                    cap = trimesh.creation.cylinder(r, h, sections=6 if r < 2 else 24)
                    cap.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1,0,0]))
                    cap.apply_translation([x, y + direction*h/2, z])
                    add("socket", cap, [c, c, c, 255])
    for mode, items in layouts.items():
        for item in items:
            equipment(item, mode)


def picture():
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetSize(1500, 2100)
    renderer = vtk.vtkRenderer()
    window.AddRenderer(renderer)
    renderer.SetBackground(0.90, 0.92, 0.95)
    renderer.SetBackground2(0.99, 0.995, 1)
    renderer.GradientBackgroundOn()
    for name, mesh, color, mode in objects:
        if mode not in ("rack", "current"):
            continue
        points = vtk.vtkPoints()
        points.SetData(numpy_to_vtk(mesh.vertices, deep=True))
        cells = vtk.vtkCellArray()
        cells.SetData(3, numpy_to_vtkIdTypeArray(mesh.faces.ravel(), deep=True))
        data = vtk.vtkPolyData()
        data.SetPoints(points)
        data.SetPolys(cells)
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputData(data)
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(normals.GetOutputPort())
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        p = actor.GetProperty()
        p.SetColor(*(np.array(color[:3])/255))
        p.SetOpacity(color[3]/255)
        p.SetAmbient(0.28)
        p.SetDiffuse(0.76)
        p.SetSpecular(0.13)
        p.SetSpecularPower(26)
        renderer.AddActor(actor)
    camera = renderer.GetActiveCamera()
    camera.SetFocalPoint(0, T2["depth"]/2, T2["overall"]/2)
    camera.SetPosition(760, -1310, 796)
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    camera.SetParallelScale(385)
    renderer.ResetCameraClippingRange()
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    grab.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetInputConnection(grab.GetOutputPort())
    writer.SetFileName(str(out / "render.png"))
    writer.Write()
    image = Image.new("RGB", (1260, 1050), "#132231")
    image.paste(Image.open(out / "render.png").resize((750,1050), Image.Resampling.LANCZOS))
    draw = ImageDraw.Draw(image)

    def text(x, y, s, size, color="#eef4f9", bold=False):
        font = ImageFont.truetype("DejaVuSans" + ("-Bold" if bold else "") + ".ttf", size)
        draw.text((x, y), s, fill=color, font=font)

    accent = "#67e4c2"
    text(802, 68, "DESKPI    /    DP-0048", 20, accent, True)
    text(800, 112, "RackMate T2", 50, bold=True)
    text(802, 190, "10″    ·    12U    ·    281 × 260 × 629 mm", 21)
    items = layouts["current"]
    used = sum(i["height"] for i in items)
    text(802, 282, f"CURRENT     /     {used:g}U RECORDED", 19, accent, True)
    for slot in range(24):
        y = 346 + (23-slot)*26
        if slot % 2:
            text(803, y+10, f"{slot//2+1:02}", 19)
        item = next((i for i in items if i["u"] <= slot/2+1 < i["u"]+i["height"]), None)
        draw.rectangle((858,y,1206,y+24), fill="#205258" if item else "#213649")
        if item and item["u"]+item["height"] == slot/2+1.5:
            text(870, y+1, item["name"][:28], 17)
    if not items:
        text(870, 638, "No devices recorded", 21)
    meta = PngImagePlugin.PngInfo()
    meta.add_text("rack-source", fingerprint())
    image.save(ROOT / "current.png", pnginfo=meta)


def viewer():
    meshes = []
    for name, mesh, rgba, mode in objects:
        coords = mesh.triangles.reshape(-1, 3)
        data = np.round(coords * 40).astype("<i2")
        meshes.append([name, mode, rgba, base64.b64encode(data).decode()])
    page = (ROOT / "viewer.html").read_text()
    payload = json.dumps([meshes, layouts], ensure_ascii=True).replace("<", "\\u003c")
    html = page.replace("/*DATA*/", payload)
    (out / "index.html").write_text(html)
    with ZipFile(ROOT / "viewer.zip", "w") as bundle:
        bundle.comment = fingerprint().encode()
        bundle.writestr(ZipInfo("index.html"), html, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    collect()
    picture()
    viewer()
