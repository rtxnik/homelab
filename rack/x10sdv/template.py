"""A4 landscape at 20 pixels/mm. Stand behind the case, looking toward the front."""
from pathlib import Path
import tomllib
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
c = tomllib.loads((root/"config.toml").read_text())
sheet = Image.new("L",(5940,4200),255)
d = ImageDraw.Draw(sheet)


def point(x,z):
    return round((148.5-x)*20),round((169-z)*20)


def label(x,z,text,size=3):
    d.text(point(x,z),text,font=ImageFont.truetype("DejaVuSans.ttf",int(size*20)),fill=0,anchor="mm")


def rect(x,z,w,h):
    d.rectangle([point(x+w,z+h),point(x,z)],outline=0,width=3)


def cross(x,z,r):
    d.ellipse([point(x+r,z+r),point(x-r,z-r)],outline=0,width=3)
    d.line([point(x-r-1,z),point(x+r+1,z)],0,2)
    d.line([point(x,z-r-1),point(x,z+r+1)],0,2)


label(0,151,"X10SDV     /     3U     •     REAR VIEW     /     1:1",5)
label(0,141,"A4 landscape   |   Print at 100%   |   Disable Fit to page   |   Check the 100 mm bar first")
rect(-104,0,208,128.4)
for x in c["fans"]:
    cross(x,95,28.5)
    for dx in [-25,25]:
        for dz in [-25,25]:
            cross(x+dx,95+dz,2.3)
rect(88,15,12,40)
rect(-90.1,9,13.2,79)
label(-83.5,47,"PCIe",2.5)
x,z,w,h = [c[k] for k in ("io_window_x_offset","io_bottom","io_width","io_height")]
rect(-76.9,z-3,164.9,h+6)
rect(x,z,w,h)
label(x+w/2,37,"CUT INNER LINE    /    158.75 × 44.45 mm",3.5)
label(x+w/2,29,"Trial X only. Outer line is the 3 mm clip pocket.")
label(x+w/2,20,"Record both port edges from PCB X = 0. Allow 1 mm at each end.")
for x in [-85,85]:
    d.line([point(x,-3),point(x,4)],0,4)
    label(x,-7,"PCB X = 0" if x<0 else "PCB X = 170")
d.line([point(50,-13),point(-50,-13)],0,4)
for x in range(-50,51,10):
    d.line([point(x,-10),point(x,-16)],0,4)
label(0,-20,"100 mm")
label(0,-28,"Port limits from X = 0   ______  /  ______ mm        Shield fit  ______        Date  ______")
sheet.convert("1").save(root/"rear-template.pdf",resolution=508)
