"""Rebuild the Creality Print 7.3 projects from the geometry kit."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
assets = root/"creality"
out = root.parent/"out/x10sdv"
panel = "09-panel-Grip02-K2Plus.3mf"
travel3 = "09-panel-Grip02-Travel3-K2Plus.3mf"
grille = "09-panel-Grip02-Grille-K2Plus.3mf"
panel_variants = (travel3,grille)


def mesh(blob):
    # Creality stores mesh coordinates relative to the centre of the bounding box.
    with ZipFile(BytesIO(blob)) as source:
        model = ET.fromstring(source.read("3D/3dmodel.model"))
    body, = model.findall("./{*}resources/{*}object/{*}mesh")
    vertices = [tuple(float(v.get(a)) for a in "xyz") for v in body.find("{*}vertices")]
    centre = [(min(axis)+max(axis))/2 for axis in zip(*vertices)]

    def point(v):
        return tuple(f"{x-c:.9f}".rstrip("0").rstrip(".") for x,c in zip(v,centre))

    lines = ["<mesh>", "    <vertices>"]
    lines.extend('     <vertex x="%s" y="%s" z="%s"/>' % point(v) for v in vertices)
    lines.extend(["    </vertices>", "    <triangles>"])
    for t in body.find("{*}triangles"):
        lines.append('     <triangle v1="{v1}" v2="{v2}" v3="{v3}" />'.format(**t.attrib))
    lines.extend(["    </triangles>", "   </mesh>"])
    return "\n".join(lines).encode()


def process_profile(data, label, **overrides):
    settings = json.loads(data)
    settings.update(overrides)
    for key in ("name","print_settings_id"):
        settings[key] = settings[key].replace("Grip 02 Gyroid",f"Grip 02 {label} Gyroid")
    return (json.dumps(settings,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()


def panel_filament(data):
    settings = json.loads(data)
    profile = "Hyper ABS - Panel Travel 3mm @Creality K2 Plus 0.4 nozzle"
    settings["filament_retraction_minimum_travel"] = ["3"]
    settings["filament_settings_id"] = [profile]
    if settings["name"] != "project_settings":
        settings["name"] = profile
    return (json.dumps(settings,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()


def projects(templates, meshes, full):
    jobs = {}
    for entry in templates.namelist():
        folder,_,path = entry.partition("/")
        if path.startswith("3D/Objects/"):
            jobs.setdefault(folder,{})[path] = Path(path).stem.rsplit("_",1)[0]
    if panel not in jobs or any(name in jobs for name in panel_variants):
        raise ValueError("Expected one original panel template for all panel projects")
    for variant in panel_variants:
        jobs[variant] = jobs[panel]
    hashes = {}
    for line in (assets/"SHA256SUMS").read_text().splitlines():
        expected,name = line.split("  ")
        if Path(name).name!=name or not name.endswith(".3mf"):
            raise ValueError(f"Invalid project name: {name}")
        if name in hashes:
            raise ValueError(f"Duplicate entry in project list: {name}")
        hashes[name] = expected
    if len(hashes)!=15 or hashes.keys()!=jobs.keys():
        raise ValueError("Incomplete project list for the archived templates")
    selected = [(name,hashes[name],objects) for name,objects in jobs.items()
                if full or set(objects.values()) <= meshes.keys()]
    if not full and len(selected)!=8:
        raise ValueError("Incomplete mesh set for the eight fit projects")
    return selected


def project(name, objects, templates, meshes):
    ramp = len(objects)>1
    template = panel if name in panel_variants else name
    result = BytesIO()
    with ZipFile(result,"w") as z:
        for entry in templates.namelist():
            folder,_,path = entry.partition("/")
            if folder not in ("shared",template):
                continue
            data = templates.read(entry)
            if path in objects:
                data = data.replace(b"<mesh/>",meshes[objects[path]])
            if path in ("Metadata/project_settings.config","Metadata/process_settings_1.config"):
                if ramp:
                    data = process_profile(data,"Ramp12",slow_down_layers="12")
                elif name==grille:
                    data = process_profile(data,"Panel Grille",
                                           only_one_wall_first_layer="1",filter_out_gap_fill="1.5")
            if name==travel3 and path in ("Metadata/project_settings.config","Metadata/filament_settings_1.config"):
                data = panel_filament(data)
            # Preserve the original ZIP timestamps and permissions for the handoff hashes.
            item = ZipInfo(path,(2026,12,19 if ramp else 16,0,0,0))
            item.create_system = 3  # Unix, even when rebuilding on Windows.
            item.external_attr = 0o100644 << 16
            z.writestr(item,data,compress_type=ZIP_DEFLATED,compresslevel=6)
    return result.getvalue()


def rebuild(dest, full):
    source = out/"x10sdv-print.zip" if full else root/"coupons.zip"
    if not source.is_file():
        raise FileNotFoundError(f"{source} is missing. Run make release from {root} first.")
    with ZipFile(source) as kit:
        meshes = {Path(k).stem:mesh(kit.read(k)) for k in kit.namelist() if k.endswith(".3mf")}
    pending = {}
    with ZipFile(assets/"templates.zip") as templates:
        for name,expected,objects in projects(templates,meshes,full):
            data = project(name,objects,templates,meshes)
            if hashlib.sha256(data).hexdigest()!=expected:
                raise ValueError(f"{name}: project differs from the checked handoff")
            path = dest/name
            if path.exists():
                if path.read_bytes()!=data:
                    raise FileExistsError(f"{path} has local changes. Choose another --out directory.")
            else:
                pending[path] = data
    dest.mkdir(parents=True,exist_ok=True)
    for path,data in pending.items():
        with path.open("xb") as f:
            f.write(data)
    print(f"{len(pending)} new projects in {dest}")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=out/"creality")
    parser.add_argument("--all",action="store_true",help="include enclosure parts from make release")
    args = parser.parse_args()
    rebuild(args.out,args.all)
