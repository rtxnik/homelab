"""Validate checked models and ship only geometry, instructions and evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from walls import sections, check_brim, check_sections

root = Path(__file__).resolve().parents[1]
out = root.parent/"out/x10sdv"


def verify_plate(name, height):
    folder = out/"slice"/name
    report = json.loads((folder/f"{name}.slice.json").read_text())
    plate, = report["plates"]
    if (report["warnings"] or plate["support_g"] != 0 or
            any("support" in feature.lower() for feature in plate["features_g"])):
        raise ValueError(f"{name}: unexpected supports or slicer warnings")
    if plate["features_g"].get("Brim",0) <= 0:
        raise ValueError(f"{name}: missing brim extrusion")
    if (abs(plate["max_z_mm"]-height)>.2 or plate["layers"]!=round(height/.2)
            or plate["weight_g"]<=0):
        raise ValueError(f"{name}: unexpected slice height or mass")
    # Read settings back from the output. A zero with detection off proves nothing.
    job = folder/plate["gcode"]
    with job.open("rb") as f:
        header = f.read(16384).decode(errors="replace")
        f.seek(-65536,2)
        tail = f.read().decode(errors="replace")
    found = re.findall(r"^EXCLUDE_OBJECT_DEFINE NAME=(.+?)_id_",header,re.M)
    if [n.removesuffix(".stl") for n in found]!=[name]:
        raise ValueError(f"{name}: expected one object on its own plate")
    required = dict(nozzle_diameter="0.4",initial_layer_print_height="0.2",layer_height="0.2",
                    curr_bed_type="Textured PEI Plate",use_relative_e_distances="1",
                    xy_hole_compensation="0",xy_contour_compensation="0",
                    filament_shrink="100%",filament_shrinkage_compensation_z="100%",
                    wall_loops="6",bottom_shell_layers="5",top_shell_layers="5",
                    sparse_infill_density="30%",sparse_infill_pattern="gyroid",
                    enable_support="1",support_type="normal(auto)",print_sequence="by layer",
                    initial_layer_line_width="0.5",initial_layer_speed="20",initial_layer_infill_speed="25",
                    initial_layer_acceleration="500",initial_layer_travel_speed="30%",
                    brim_type="outer_only",brim_width="10",brim_object_gap="0",elefant_foot_compensation="0")
    settings = dict(re.findall(r"^; (\w+) = (.*)$",tail,re.M))
    for key,value in required.items():
        if settings.get(key)!=value:
            raise ValueError(f"{name}: expected {key} = {value}")
    check_brim(job)
    if name in sections:
        report["wall_sections_checked"] = check_sections(name,job)
    with ZipFile(out/f"{name}.3mf") as model:
        if set(model.namelist())!={"3D/3dmodel.model","[Content_Types].xml","_rels/.rels"} or model.testzip():
            raise ValueError(f"{name}: expected a geometry-only 3MF")
    report["models"] = [Path(p).name for p in report["models"]]
    # Slicer project and G-code paths describe the local check. Neither is distributed.
    return report


def archive(path, files):
    """Write a deterministic manifest and reject damaged output."""
    hashes = []
    with ZipFile(path,"w") as bundle:
        for name,source in sorted(files.items()):
            data = source.read_bytes() if isinstance(source,Path) else source.encode()
            hashes.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
            bundle.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED,compresslevel=9)
        bundle.writestr(ZipInfo("SHA256SUMS"),"".join(hashes))
    with ZipFile(path) as bundle:
        if bundle.testzip():
            raise ValueError(f"Bad archive: {path.name}")


def package(case,coupons,specs):
    prints = case+coupons
    kit = coupons+["bridge"]
    reports = []
    evidence = {}
    heights = {}
    for name in specs:
        log = (out/f"{name}.log").read_text()
        if not log.splitlines()[-1].startswith("ok: all ") or "FAIL" in log:
            raise ValueError(f"{name}: verification incomplete")
        reports.append(log)
        for ext in ("toml","step"):
            evidence[f"cad/{name}.{ext}"] = out/f"{name}.{ext}"
    verification = "\n".join(reports)
    (out/"verify.txt").write_text(verification)
    evidence["verify.txt"] = verification.replace(str(out)+"/","")
    for name in prints:
        mesh = json.loads((out/f"{name}.render.json").read_text())
        if not (mesh["watertight"] and mesh["winding_consistent"] and mesh["bodies"]==1):
            raise ValueError(f"{name}: bad mesh")
        heights[name] = mesh["size_mm"][2]
        mesh["png"] = f"{name}.png"
        evidence[f"checks/{name}.render.json"] = json.dumps(mesh,indent=2)+"\n"
        evidence[f"checks/{name}.png"] = out/f"{name}.png"
    table = ["# OrcaSlicer verification", "",
             "Each job uses one plate. Keep the bridge after it passes the fit trial.", "",
             "| Plate | Layers | Height (mm) | Mass (g) | Seconds | Support (g) | Wall sections |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name,height in heights.items():
        check = verify_plate(name,height)
        evidence[f"checks/{name}.slice.json"] = json.dumps(check,indent=2)+"\n"
        plate, = check["plates"]
        table.append(f'| {name} | {plate["layers"]} | {height:g} | {plate["weight_g"]:.2f} | '
                     f'{plate["time_s"]} | {plate["support_g"]:g} | {check.get("wall_sections_checked","")} |')
    (out/"slices.md").write_text("\n".join(table)+"\n")
    start = """# X10SDV · reinforced 3U fit trial

1. Print [the A4 templates](rear-template.pdf) at 100%. Check both 100 mm scales.
2. Review [the hardware](docs/BOM.md). Check the real board, insert dimensions,
   low-profile bracket, rails and full-depth metal shelf in U1.
3. Follow [the K2 Plus print card](docs/printing.md). Load only `first-layer.3mf` as
   geometry in Creality Print. Apply the settings before slicing. Watch both layers.
   Stop on lifting or dragging. After it passes, print `bridge` alone. Continue
   with one sample at a time. Keep the exported orientation and turn supports off.
4. Complete [the fit record](docs/coupons.md). Save the bridge if it passes.
   Stop on any mismatch. The previous grouped job failed after small parts came loose.
"""
    samples = {"README.md":start,"rear-template.pdf":root/"rear-template.pdf"}
    for doc in ("coupons","printing","BOM"):
        samples[f"docs/{doc}.md"] = root/f"docs/{doc}.md"
    files = samples.copy()
    for name in kit:
        for ext in ("stl","3mf"):
            samples[f"{name}.{ext}"] = out/f"{name}.{ext}"
    archive(root/"coupons.zip",samples)
    files["README.md"] += """
Find the two-layer trial and coupons in `samples/` and the reusable bridge in `case/`.
After the checks, use one file per remaining part from `case/`. Pick either STL or 3MF.
Print the rear and deck first and the large base last. See the [exploded view](assembly.png),
[assembly order](docs/assembly.md) and [job estimates](slices.md).
Support the entire floor on the rated metal shelf. Do not suspend the unit from the ears.
"""
    files.update({"installed.png":root/"installed.png","assembly.png":root/"assembly.png",
                  "docs/assembly.md":root/"docs/assembly.md","slices.md":out/"slices.md"})
    for name in prints:
        folder = "case" if name in case else "samples"
        for ext in ("stl","3mf"):
            files[f"{folder}/{name}.{ext}"] = out/f"{name}.{ext}"
    archive(out/"x10sdv-print.zip",files)
    for doc in ("dfm_exceptions","parity_report","research"):
        evidence[f"docs/{doc}.md"] = root/f"docs/{doc}.md"
    evidence["README.md"] = files["README.md"]+"""
See [the CAD reports](verify.txt), [assumptions](docs/research.md),
[print exceptions](docs/dfm_exceptions.md) and [OBJ comparison](docs/parity_report.md).
Open `cad/system.step` for the internal layout and `cad/installed.step` for the T2 assembly.
"""
    evidence["config.toml"] = root/"config.toml"
    evidence["devices.toml"] = root/"devices.toml"
    archive(out/"x10sdv-fit.zip",files|evidence)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    for flag in ("case","coupons","specs"):
        parser.add_argument("--"+flag,nargs="+",required=True)
    package(**vars(parser.parse_args()))
