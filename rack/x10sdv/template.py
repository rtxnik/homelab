"""Four actual-size A4 landscape templates at 20 px/mm, in human inspection views."""
from itertools import product
from pathlib import Path
import tomllib
from PIL import Image, ImageDraw, ImageFont
from layout import dimensions

root = Path(__file__).resolve().parent
c = dimensions()
rack = tomllib.loads((root.parent/"t2.toml").read_text())
pages = []


def pt(x,y):
    return round(x*20),round(y*20)


def line(x1,y1,x2,y2):
    d.line([pt(x1,y1),pt(x2,y2)],0,3)


def text(x,y,msg,size=3.0,bold=False,align="mm"):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    d.text(pt(x,y),msg,font=ImageFont.truetype(name,int(size*20)),fill=0,anchor=align)


def rect(x,y,w,h,r=0):
    d.rounded_rectangle([pt(x,y),pt(x+w,y+h)],radius=round(r*20),outline=0,width=3)


def cross(x,y,r):
    d.ellipse([pt(x-r,y-r),pt(x+r,y+r)],outline=0,width=3)
    line(x-r-1,y,x+r+1,y)
    line(x,y-r-1,x,y+r+1)


def page(title):
    global d
    sheet = Image.new("L",(5940,4200),255)
    pages.append(sheet)
    d = ImageDraw.Draw(sheet)
    text(12,12,f"X10SDV    /    3U      •      {title}",4.4,True,"lm")
    text(285,12,f"1 : 1      /      0{len(pages)}  OF  05",3.5,True,"rm")
    line(12,18,285,18)
    text(12,198,"A4 landscape    /    Actual size    /    Disable Fit to page    /    Verify both scales before use",2.9,False,"lm")
    line(184,196,284,196)
    line(12,55,12,155)
    for i in range(0,101,10):
        line(184+i,194,184+i,198)
        line(10,55+i,14,55+i)
    text(234,191,"100 mm",2.6)
    text(12,50,"100",2.5)
    text(12,160,"mm",2.5)


def rear():
    page("REAR PANEL    /    LOOKING IN FROM BEHIND")
    cx,bottom = 148.5,160
    rect(cx-c["width"]/2,bottom-c["height"],c["width"],c["height"])
    text(cx,25,"PCB X = 0 is on the right in this view. Check port edges, fan pattern, cable sleeve and bracket.")
    for x in c["fans"]:
        y = bottom-c["fan_height"]
        cross(cx-x,y,c["fan_d"]/2)
        for dx,dz in product([-c["fan_pitch"]/2,c["fan_pitch"]/2],repeat=2):
            cross(cx-x+dx,y+dz,c["fan_clearance_d"]/2)
    for x,z in product([-c["panel_x"],c["panel_x"]],c["rear_z"]):
        cross(cx-x,bottom-z,c["screw_clearance_d"]/2)
    x,z,w,h = c["cable_slot"]
    rect(cx-x-w,bottom-z-h,w,h,4)
    text(cx-x-w/2,bottom-z-h/2,"CABLE",2.6)
    bx = cx-c["bracket_x"]
    height = c["flange_z"]-c["ledge_height"]
    tab = c["tab_width"]
    rect(bx-tab/2,bottom-height,tab,height-c["slot_bottom"],1.5)
    x0,w,h = c["flange_slot"]
    rect(cx+x0,bottom-c["flange_z"]-h,w,h,.5)
    text(bx,bottom-43,"PCIe",2.5)
    x,z,w,h = [c[k] for k in ("io_window_x_offset","io_bottom","io_width","io_height")]
    left = cx-x-w
    band,r = c["clip_band"],c["io_corner"]
    rect(left-band,bottom-z-h-band,w+2*band,h+2*band,r+band)
    rect(left,bottom-z-h,w,h,r)
    text(left+w/2,bottom-38,"CUT THE INNER LINE     /     158.75 × 44.45 mm",3.5,True)
    text(left+w/2,bottom-29,"Outer line marks the clip band. Check the actual shield in printed sample B.")
    text(left+w/2,bottom-21,f"Trial opening from board zero   {85+x:.2f} … {85+x+w:.2f} mm")
    for x in [-85,85]:
        line(cx-x,bottom-3,cx-x,bottom+3)
        text(cx-x,bottom+7,"PCB X = 0" if x<0 else "PCB X = 170",2.8,True)
    text(cx,178,"Port limits from X = 0   ______  /  ______ mm       Allow 1 mm at both ends.       Shield fit   ______")


def front():
    page("FRONT PANEL    /    RACK AND DRIVE BAY")
    cx,bottom = 148.5,164
    w,h = c["face_width"],c["face_height"]
    rect(cx-w/2,bottom-h,w,h)
    text(cx,25,"Align to the actual rails at U2–U4. Confirm all eight slots and the bearing surface under the case.")
    for x,z in product([-rack["spacing"]/2,rack["spacing"]/2],c["ear_z"]):
        sw,sh = c["ear_slot"]
        rect(cx+x-sw/2,bottom-z-sh/2,sw,sh,sh/2)
        line(cx+x-2,bottom-z,cx+x+2,bottom-z)
        line(cx+x,bottom-z-2,cx+x,bottom-z+2)
    for x,z in product([-c["panel_x"],c["panel_x"]],c["panel_z"]):
        cross(cx+x,bottom-z,c["screw_clearance_d"]/2)
    w,h,z = c["bezel"]
    rect(cx+c["dock_x"]-w/2,bottom-z-h,w,h,1.5)
    text(cx+c["dock_x"],56,f"BEZEL   /   {w:.1f} × {h:.1f} mm",3.7,True)
    text(cx+c["dock_x"],64,"Check the full face and clearance for all eight trays.")
    for x,z,diameter in c["controls"]:
        cross(cx+x,bottom-z,diameter/2)
    text(cx,110,"RACKMATE T2    /    U2 – U4",4.5,True)
    text(cx,122,"Rail centres   236.52 mm        •        Face   252 × 132.5 mm")
    text(cx,132,"U1 carries the metal shelf. The printed ears only locate the front.")
    text(cx,177,"Rail pitch   ______ mm       Hardware   ______       Shelf top relative to U2 start   ______ mm    (target +0.425)")


def motherboard():
    page("MAINBOARD    /    TOP VIEW")
    x0,y0 = 26,20
    rect(x0,y0,170,170)
    for name,(x,y) in zip("CFHJ",c["board"]):
        a,b = x0+85+x,y0+235-y
        cross(a,b,c["screw_clearance"]/2)
        text(a+(7 if x<0 else -7),b,name,3.2,True)
    slot = c["pcie_center"]+85
    line(x0+slot,55,x0+slot,150)
    text(x0+12,65,"PCIe centre",2.7,False,"lm")
    text(x0+12,72,f"trial X = {slot:.2f}",2.7,False,"lm")
    text(111,29,"REAR    /    PORTS",3.2,True)
    text(111,181,"FRONT",3.2,True)
    text(111,97,"170 × 170 mm",4.5,True)
    text(111,107,"Match all four holes without bending the board.")
    text(111,115,"The small circles show the trial M3 clearance.")
    text(239,42,"FROM THE REAR LEFT",3.2,True)
    text(239,51,"X right     /     Y toward front",2.8)
    for i,(name,(x,y)) in enumerate(zip("CFHJ",c["board"])):
        text(239,66+10*i,f"{name}      {x+85:.2f}   /   {235-y:.2f} mm")
    text(239,118,"Note any mismatch",3.2,True)
    for y in (132,147,162):
        line(207,y,273,y)


def cage():
    page("ICY DOCK    /    SIDE AND PCIe FIT")
    text(148.5,28,"Use each side of the metal cage. Align the body bottom and its front datum, excluding any projecting latch.")
    x0,y0 = 35,86
    rect(x0,y0-c["dock_height"],c["dock_depth"],c["dock_height"])
    for y,z in product(c["dock_y"],c["dock_offsets"]):
        cross(x0+y,y0-z,c["bolt_clearance"]/2)
    for y in c["dock_y"]:
        line(x0+y,y0,x0+y,y0+3)
        text(x0+y,y0+7,f"{y:.2f}")
    text(x0,y0+7,"FRONT",2.7,True,"lm")
    text(223,51,"MB038SP-B",3.8,True)
    text(223,61,"Side rows    10.0  /  21.8 mm")
    text(223,70,"Stations    52.35  /  131.55 mm")
    text(223,79,"Check the supplied M3 × 2.5 heads.")
    sw,sh = c["shim_width"],c["shim_height"]
    sx,sy = 264,72
    text(sx,sy-sh-5,"4 SHIMS",2.7,True)
    rect(sx-sw/2,sy-sh,sw,sh)
    for z in c["dock_offsets"]:
        cross(sx,sy-z+c["shim_lift"],c["bolt_clearance"]/2)
    text(sx,sy+5,f"{sw} × {sh}",2.7)
    text(233,90,"Match shim thickness to the measured side gap.",2.7)
    line(24,103,278,103)
    text(29,115,"LOW-PROFILE BRACKET    /    TOP VIEW",3.4,True,"lm")
    text(29,127,"Face the bend out of the rear wall. Check the side notch.",2.9,False,"lm")
    text(29,136,f"This trial uses a {c['bolt_clearance']:g} mm through hole and M3 clamp.",2.9,False,"lm")
    x,y = 53,160
    # Looking down with the rack rear up. The 6.35 dimension starts at mid-bend.
    w,h = c["flange_width"],c["flange_depth"]
    notch = x+c["flange_offset"]+c["notch_offset"]
    half = c["notch_width"]/2
    centre = y-c["notch_depth"]
    line(x,y,x+w,y)
    line(x+w,y,x+w,y-h)
    line(x+w,y-h,x,y-h)
    for sign,end in [(-1,y-h),(1,y)]:
        edge = centre+sign*half
        line(x,end,x,edge)
        line(x,edge,notch,edge)
    d.arc([pt(notch-half,centre-half),pt(notch+half,centre+half)],-90,90,fill=0,width=3)
    cross(x+c["clamp_x"]-c["flange_left"],y-(c["depth"]+c["clamp_projection"]-c["bend_y"]),c["bolt_clearance"]/2)
    text(80,149,"Rear edge",2.8,False,"lm")
    text(80,159,"Bend datum",2.8,False,"lm")
    text(29,166,"Check with the real M3 shank on B. The notch opens to the side.",2.6,False,"lm")
    text(29,176,"Mismatch   ________________________________",3,False,"lm")
    text(216,115,"BRACKET    /    BLADE",3.4,True)
    blade,width,tab = c["blade_body"],c["blade_width"],c["tongue_width"]
    rect(184,137,blade,width)
    rect(184+blade,137+(width-tab)/2,c["tongue_height"],tab)
    text(220,146,f"{c['blade_height']:.2f} mm overall",2.7)
    text(220,166,"Schematic only. Check the real bend and tab.",2.7)


def record():
    page("FIT RECORD    /    K2 PLUS  •  HYPER ABS")
    text(24,27,"Date   ____________       Spool   ____________________       Creality Print   __________       Nozzle / bed / chamber   __________________",3,False,"lm")
    text(24,36,"0.4 mm nozzle    /    0.20 mm Strength    /    6 walls    /    5 top and bottom    /    30% gyroid    /    Textured PEI    /    CFS slot ____",2.9,False,"lm")
    for x,heading in ((24,"MARK"),(53,"CHECK ON THE COOLED PART"),(204,"OBSERVATION  /  mm")):
        text(x,49,heading,3.1,True,"lm")
    line(24,55,276,55)
    rows = [
        ("First layer","Check joined lines, attached brim, flat corners and open slot"),
        ("Bridge","Check the cooled base for rocking and first-layer flare"),
        ("A","Jaw gap at both ends and rows. Target 146.4 to 146.6"),
        ("A2","Measure width and slide by hand. Sight both rows at 10 and 21.8"),
        ("A + cage","M3 × 2.5, no bottoming. Record shims L / R at each station"),
        ("B","Latch the whole shield in the 1.2 rim. No cracking or looseness"),
        ("B + card","Check the side notch and through bolt. No force on the card"),
        ("C1–C3","Insert OD and length, cold bores, final fit and thread after cooling"),
        ("D","Use M3 × 12 with stations 4 and 3. Nut stays put, heads flush"),
        ("C","Fit the 3.6 lid station to the selected post with M3 × 8"),
        ("E","Check bridge with two nuts and both M3 × 16 heads flush"),
        ("Controls","Fit switch, LED holders, fan screws and actual panel hardware"),
        ("Rack","Check pitch, shelf support, cable path and lid clearance")]
    for i,(key,meaning) in enumerate(rows):
        y = 61+9*i
        text(24,y,key,2.8,True,"lm")
        text(53,y,meaning,2.9,False,"lm")
        line(204,y+3,276,y+3)
    text(24,181,"Stop if a joint binds, cracks, spins or bows. Record changes before rebuilding the affected parts.",3.2,True,"lm")


rear()
front()
motherboard()
cage()
record()
images = [sheet.convert("1") for sheet in pages]
images[0].save(root/"rear-template.pdf",resolution=508,save_all=True,
               append_images=images[1:],title="X10SDV 3U fit templates",
               creationDate=None,modDate=None)
