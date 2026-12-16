"""Show the six printable solids in assembly coordinates and the exposed card bay."""
from pathlib import Path
import sys

import trimesh
from build123d import import_step
from PIL import Image, ImageDraw, ImageFont, ImageColor

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/"cad"))
from preview import render, out

colors = {"base":"#566882","lid":"#869bb8","panel":"#3e566d","rear":"#637e98",
          "deck":"#119c94","bridge":"#ff7737","HBA":"#deaa3d","X10SDV":"#688e82"}
parts = {}
for solid in import_step(out/"x10sdv/system.step").children:
    if solid.label in colors:
        vertices,faces = solid.tessellate(.08,.45)
        parts[solid.label] = trimesh.Trimesh([tuple(p) for p in vertices],faces)


def view(shifts, angle, tilt, focus, scale, size):
    scene = []
    for name,offset in shifts.items():
        mesh = parts[name].copy().apply_translation(offset)
        scene.append((name,mesh,ImageColor.getrgb(colors[name])+(255,),"parts"))
    return render("parts",angle,tilt,scene=scene,focus=focus,scale=scale,size=size)


paper,ink,muted = "#f3f5f7","#142b3c","#4a6276"
sheet = Image.new("RGB",(1740,1380),paper)
d = ImageDraw.Draw(sheet)


def label(x,y,text,size=22,color=ink,bold=False,anchor="lm"):
    font = ImageFont.truetype("DejaVuSans"+("-Bold" if bold else "")+".ttf",size)
    d.text((x,y),text,font=font,fill=color,anchor=anchor)


def paste(view,x,y):
    sheet.paste(view,(x,y),view)


label(58,68,"X10SDV   /   3U",47,bold=True)
label(1680,65,"ASSEMBLY GUIDE     /     SIX PRINTED PARTS",23,muted,True,"rm")
d.line((56,121,1684,121),fill="#bac8d4",width=2)
d.line((1178,155,1178,1290),fill="#c4cfd7",width=2)
shifts = dict(base=(0,0,-27),deck=(0,0,155),bridge=(-22,0,213),
              lid=(0,0,301),panel=(0,-218,0),rear=(0,213,0))
paste(view(shifts,-.76,.445,(0,118,164),344,(1160,1160)),12,137)
# Match file names and fastener counts to the physical joints.
for name,note,x,y,elbow,point in [
        ("lid","6 × M3 × 8",68,241,(260,282),(404,312)),
        ("rear","4 × M3 × 12",68,425,(141,488),(143,630)),
        ("bridge","2 × M3 × 16  /  1 × M3 × 35",305,438,(372,497),(419,524)),
        ("deck","3 × M3 × 8",922,419,(912,468),(760,560)),
        ("base","13 vertical inserts",70,1086,(296,1052),(435,948)),
        ("panel","4 × M3 × 12",935,705,(1061,771),(1110,928))]:
    label(x,y,name+".stl",25,bold=True)
    label(x,y+34,note,19,muted)
    d.line([elbow,point],fill="#879cac",width=2)
    u,v = point
    d.ellipse((u-6,v-6,u+6,v+6),fill=colors[name],outline="white",width=3)

label(1216,176,"UNDER THE CAGE",26,bold=True)
label(1216,218,"Looking down with the lid off",20,muted)
paste(view(dict.fromkeys(("base","deck","bridge","X10SDV","HBA"),(0,0,0)),
           -.10,6.5,(0,118,60),147,(492,545)),1208,240)
for i,(key,title) in enumerate([("deck","Removable deck"),("bridge","Crosspiece above the card"),("HBA","Trial HBA envelope")]):
    y=813+i*44
    d.rounded_rectangle((1217,y-9,1235,y+9),radius=4,fill=colors[key])
    label(1250,y,title,21)
d.line((1216,956,1684,956),fill="#c4cfd7",width=2)
label(1216,1012,"BEFORE LOADING",23,bold=True)
for i,line in enumerate(["Fit the board and card first.","Bolt the bridge to the deck.","Lower both onto the supports.","Fasten the cage from both sides."]):
    label(1216,1065+i*42,line,20,muted)
label(58,1328,"U2 – U4    /    Support the full floor on a rated metal shelf in U1. The front ears locate the chassis.",22,ink,True)
sheet.quantize(colors=256,method=Image.Quantize.MAXCOVERAGE,dither=Image.Dither.NONE).save(root/"assembly.png",optimize=True)
