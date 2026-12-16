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
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
from PIL import ImageFilter, Image, ImageDraw, ImageFont, PngImagePlugin
from details import frame, grouped, equipment
from rack10 import ROOT, T2, inventory, placement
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
            if item.get("model") == "x10sdv":
                from nas import server
                for name, mesh, color in server(item):
                    add(name, mesh, color, mode)
                continue
            if item.get("support"):
                from details import block, DARK
                add("support",block([208,240,3],[0,120,item["bottom"]+item["mm"]+.425-1.5]),list(DARK),mode)
                continue
            for mesh, color in grouped(equipment(item)):
                add(item["name"], mesh, color, mode)


finish = (ROOT / "finish.glsl").read_text()


def render(selected, azimuth, tilt, detail=False, *, scene=None, focus=None, scale=None, size=None):
    size = size or ((1100,850) if detail else (760,1140))
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetSize(2*size[0],2*size[1])
    window.SetAlphaBitPlanes(1)
    renderer = vtk.vtkRenderer()
    window.AddRenderer(renderer)
    renderer.SetBackground(0.95, 0.95, 0.96)
    renderer.SetBackgroundAlpha(0)
    for name, mesh, color, mode in (objects if scene is None else scene):
        if mode not in ("rack", selected) or (detail and (mode=="rack" or name=="support")):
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
    if focus is None:
        if detail:
            center = next(i["bottom"]+i["mm"]/2 for i in layouts[selected] if i.get("model")=="x10sdv")
            focus = (0,119,center)
        else:
            focus = (0,T2["depth"]/2,T2["overall"]/2)
    camera.SetFocalPoint(*focus)
    camera.SetPosition(focus[0]+1800*np.sin(azimuth),focus[1]-1800*np.cos(azimuth),focus[2]+1800*tilt)
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    camera.SetParallelScale(scale or (151 if detail else 367))
    renderer.ResetCameraClippingRange()
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    grab.SetInputBufferTypeToRGBA()
    grab.Update()
    rgba = vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars())
    image = Image.fromarray(rgba.reshape(2*size[1],2*size[0],4)[::-1])
    window.Finalize()
    return image.resize(size, Image.Resampling.LANCZOS)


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
    for x, mode, azimuth, tilt in [(447, "current", .54, .285), (1210, "planned", -.29, .145)]:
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
                             (860, "PLANNED", f"{sum(i['height'] for i in layouts['planned']):g}U allocated")]:
        draw.rounded_rectangle((x,1252,x+12,1275),radius=3,fill=red)
        text(x+32,1253,label,24,bold=True)
        text(x+230,1253,value,24,muted)
    meta = PngImagePlugin.PngInfo()
    meta.add_text("rack-source", fingerprint())
    image.quantize(colors=256,method=Image.Quantize.MAXCOVERAGE,dither=Image.Dither.NONE).save(ROOT / "current.png",pnginfo=meta,optimize=True)


def case_picture():
    card = Image.new("RGB",(1580,1000),"#eff1f4")
    draw = ImageDraw.Draw(card)
    ink = "#182331"
    def title(x,y,words,size,color=ink):
        draw.text((x,y), words, font=ImageFont.truetype("DejaVuSans-Bold.ttf",size),fill=color)
    title(58,40,"X10SDV    /    3U",48)
    title(62,115,"8 × 2.5″     ·     ICY DOCK MB038SP-B     ·     MINI-ITX",21,"#506070")
    title(1135,50,"RACKMATE  T2",29)
    selected, server = placement(layouts)
    u = server["u"]
    title(1136,101,f"U{u:g} – U{u+2:g}    /    SUPPORT AT U{u-1:g}",17,"#586773")
    draw.line((1060,50,1060,948),fill="#c9d0d9",width=2)
    for detail,x,y,width in [(True,12,157,1030),(False,1075,157,500)]:
        view = render(selected,.53 if detail else -.33,.34 if detail else .14,detail)
        view.thumbnail((width,800),Image.Resampling.LANCZOS)
        mask = Image.new("L",card.size)
        _,_,right,bottom = view.getbbox()
        ImageDraw.Draw(mask).ellipse((x+75,y+bottom-120,x+right-16,y+bottom+5),fill=90)
        card.paste("#243245",(0,0,*card.size),mask.filter(ImageFilter.GaussianBlur(31)))
        card.paste(view,(x,y),view)
    card.resize((1422,900),Image.Resampling.LANCZOS).save(ROOT/"x10sdv/installed.png",optimize=True)


def viewer():
    meshes = []
    for name, mesh, rgba, mode in objects:
        coords = mesh.triangles.reshape(-1, 3)
        data = np.round(coords * 40).astype("<i2")
        # Delta-code positions so repeated cylinders compress efficiently in the offline ZIP.
        delta = np.diff(data,axis=0,prepend=np.zeros((1,3),dtype="<i2"))
        meshes.append([name, mode, rgba, base64.b64encode(delta.T.copy()).decode()])
    page = (ROOT / "viewer.html").read_text()
    payload = json.dumps([meshes, layouts], ensure_ascii=True).replace("<", "\\u003c")
    html = page.replace("/*DATA*/", payload).replace("/*FINISH*/", finish)
    if placement(layouts)[0] == "current":
        html = html.replace('value="planned" selected','value="planned"').replace('value="current"','value="current" selected')
    (out / "index.html").write_text(html)
    with ZipFile(ROOT / "viewer.zip", "w") as bundle:
        bundle.comment = fingerprint().encode()
        bundle.writestr(ZipInfo("index.html"), html, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    collect()
    picture()
    case_picture()
    viewer()
