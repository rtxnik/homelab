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
from PIL import ImageFilter, Image, ImageDraw, ImageFont, PngImagePlugin
from details import frame, grouped, equipment
from rack10 import ROOT, T2, inventory
from check import fingerprint

out = ROOT / "out"
layouts = inventory()
objects = []


def add(name, mesh, color, mode="rack"):
    objects.append((name, mesh, color, mode))


def collect():
    rack = trimesh.load_scene(out / "t2.glb")
    for name in rack.graph.nodes_geometry:
        matrix, geometry = rack.graph[name]
        mesh = rack.geometry[geometry].copy().apply_transform(matrix)
        mesh.apply_scale(1000)
        mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1,0,0]))
        add(name, mesh, mesh.visual.material.baseColorFactor.tolist())
    for mesh, color in grouped(frame()):
        add("trim", mesh, color)
    for mode, items in layouts.items():
        for item in items:
            for mesh, color in grouped(equipment(item)):
                add(item["name"], mesh, color, mode)


finish = (ROOT / "finish.glsl").read_text()


def render(selected, azimuth, tilt):
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetSize(1520, 2280)
    window.SetAlphaBitPlanes(1)
    renderer = vtk.vtkRenderer()
    window.AddRenderer(renderer)
    renderer.SetBackground(0.95, 0.95, 0.96)
    renderer.SetBackgroundAlpha(0)
    for name, mesh, color, mode in objects:
        if mode not in ("rack", selected):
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
        mapper.SetVBOShiftScaleMethod(0)
        mapper.SetInputConnection(normals.GetOutputPort())
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        p = actor.GetProperty()
        p.SetColor(*(np.array(color[:3])/255))
        p.SetOpacity(color[3]/255)
        shader = actor.GetShaderProperty()
        shader.AddVertexShaderReplacement("//VTK::PositionVC::Dec", True,
            "//VTK::PositionVC::Dec\nout vec3 modelPoint;", False)
        shader.AddVertexShaderReplacement("//VTK::PositionVC::Impl", True,
            "//VTK::PositionVC::Impl\nmodelPoint=vertexMC.xyz;", False)
        shader.AddFragmentShaderReplacement("//VTK::Light::Dec", True,
            "//VTK::Light::Dec\nin vec3 modelPoint;\n"+finish, False)
        paint = ", ".join(str(float(c)/255) for c in color)
        shader.AddFragmentShaderReplacement("//VTK::Light::Impl", True,
            "//VTK::Light::Impl\ngl_FragData[0]=finishSurface(modelPoint,normalize(normalVCVSOutput),vec4("+paint+"));", False)
        renderer.AddActor(actor)
    camera = renderer.GetActiveCamera()
    camera.SetFocalPoint(0, T2["depth"]/2, T2["overall"]/2)
    camera.SetPosition(1800*np.sin(azimuth), 130-1800*np.cos(azimuth), 314.5+1800*tilt)
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    camera.SetParallelScale(367)
    renderer.ResetCameraClippingRange()
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    grab.SetInputBufferTypeToRGBA()
    grab.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetInputConnection(grab.GetOutputPort())
    writer.SetFileName(str(out / "render.png"))
    writer.Write()
    image = Image.open(out / "render.png").convert("RGBA")
    return image.resize((760,1140), Image.Resampling.LANCZOS)


def picture():
    image = Image.new("RGB", (1600,1350), "#f2f3f5")
    draw = ImageDraw.Draw(image)
    ink, muted, red = "#19212b", "#556270", "#e5502a"

    def text(x, y, s, size, color=ink, bold=False, anchor="lt"):
        font = ImageFont.truetype("DejaVuSans" + ("-Bold" if bold else "") + ".ttf", size)
        draw.text((x, y), s, fill=color, font=font, anchor=anchor)

    text(68, 55, "RackMate T2", 57, bold=True)
    text(1532, 66, "DESKPI    /    10″    /    12U", 26, muted, True, "rt")
    draw.line((68,146,1532,146), fill="#c6cbd0", width=2)
    for x, mode, azimuth, tilt in [(447, "current", .54, .285), (1210, "demo", -.27, .145)]:
        rack = render(mode, azimuth, tilt)
        rack.thumbnail((692,1038),Image.Resampling.LANCZOS)
        floor = 154+rack.getbbox()[3]
        for radius, alpha, blur in [(300,44,34),(224,60,18)]:
            shade = Image.new("L",image.size)
            ImageDraw.Draw(shade).ellipse((x-radius,floor-87,x+radius,floor+13), fill=alpha)
            image.paste("#25303c",(0,0,*image.size),shade.filter(ImageFilter.GaussianBlur(blur)))
        image.paste(rack,(x-rack.width//2,154),rack)
    draw.line((68,1207,1532,1207), fill="#c6cbd0", width=2)
    for x, label, value in [(68, "CURRENT", f"{sum(i['height'] for i in layouts['current']):g}U recorded"),
                             (860, "EXAMPLE", f"{sum(i['height'] for i in layouts['demo']):g}U of accessories")]:
        draw.rounded_rectangle((x,1252,x+12,1275),radius=3,fill=red)
        text(x+32,1253,label,24,bold=True)
        text(x+230,1253,value,24,muted)
    meta = PngImagePlugin.PngInfo()
    meta.add_text("rack-source", fingerprint())
    image.quantize(colors=256,method=Image.Quantize.MAXCOVERAGE,dither=Image.Dither.NONE).save(ROOT / "current.png",pnginfo=meta,optimize=True)


def viewer():
    meshes = []
    for name, mesh, rgba, mode in objects:
        coords = mesh.triangles.reshape(-1, 3)
        data = np.round(coords * 40).astype("<i2")
        meshes.append([name, mode, rgba, base64.b64encode(data).decode()])
    page = (ROOT / "viewer.html").read_text()
    payload = json.dumps([meshes, layouts], ensure_ascii=True).replace("<", "\\u003c")
    html = page.replace("/*DATA*/", payload).replace("/*FINISH*/", finish)
    (out / "index.html").write_text(html)
    with ZipFile(ROOT / "viewer.zip", "w") as bundle:
        bundle.comment = fingerprint().encode()
        bundle.writestr(ZipInfo("index.html"), html, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    collect()
    picture()
    viewer()
