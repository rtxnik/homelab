"""Bundle only checked models. G-code and unpublished references stay local."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
out = root.parent/"out/x10sdv"
coupons = ("jaw","gauge","shield","insert")
parts = ("base","lid","panel",*coupons)
for name in parts:
    report = json.loads((out/"slice"/name/f"{name}.slice.json").read_text())
    mesh = json.loads((out/f"{name}.render.json").read_text())
    plate, = report["plates"]
    if report["warnings"] or (name != "base" and plate["support_g"] > 0):
        raise ValueError(f"{name}: slice needs attention")
    if abs(plate["max_z_mm"]-mesh["size_mm"][2]) > .2:
        raise ValueError(f"{name}: unexpected slice height")
    if not (mesh["watertight"] and mesh["winding_consistent"] and mesh["bodies"] == 1):
        raise ValueError(f"{name}: bad mesh")

reports = []
for path in sorted(out.glob("*.toml")):
    text = path.with_suffix(".log").read_text()
    if not text.splitlines()[-1].startswith("ok: all ") or "FAIL" in text:
        raise ValueError(f"{path}: verification incomplete")
    reports.append(text)
(out/"verify.txt").write_text("\n".join(reports))
with ZipFile(root/"coupons.zip","w",ZIP_DEFLATED) as z:
    for name in coupons:
        z.write(out/f"{name}.stl",f"{name}.stl")
    for path in (root/"docs/coupons.md",root/"docs/printing.md",root/"rear-template.pdf"):
        z.write(path,path.name)
with ZipFile(out/"x10sdv-fit.zip","w",ZIP_DEFLATED) as z:
    for pattern in ("*.toml","*.step","*.stl","*.render.json","verify.txt","slice/*/*.3mf","slice/*/*.slice.json"):
        for path in out.glob(pattern):
            z.write(path,str(path.relative_to(out)))
    for path in (root/"rear-template.pdf",root/"installed.png",root/"README.md",*root.glob("docs/*.md")):
        z.write(path,str(path.relative_to(root)))
