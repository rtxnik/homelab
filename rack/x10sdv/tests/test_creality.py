"""Check the delivered Creality Print projects against the actual handoff."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"tools"))
import creality

ramp = "X10SDV-Grip02-Ramp12-Tests-00-06-K2Plus.3mf"


def test_fit_projects_from_checkout(tmp_path):
    subprocess.run([sys.executable, root/"tools/creality.py", "--out", tmp_path], check=True)
    assert len(list(tmp_path.glob("*.3mf"))) == 8
    assert hashlib.sha256((tmp_path/ramp).read_bytes()).hexdigest() == (
        "a202cb8f02fc314533145e65565e29f5e8359752cb1a689f9d50aeb763db0b5c"
    )
    for path in tmp_path.glob("*.3mf"):
        grouped = path.name == ramp
        with ZipFile(path) as z:
            assert z.testzip() is None
            assert not any(name.endswith(".gcode") for name in z.namelist())
            model = ET.fromstring(z.read("3D/3dmodel.model"))
            items = model.findall("./{*}build/{*}item")
            assert len(items) == (7 if grouped else 1)
            profile = json.loads(z.read("Metadata/project_settings.config"))
            assert profile["print_sequence"] == "by layer"
            assert profile["slow_down_layers"] == ("12" if grouped else "0")
            assert profile["brim_type"] == "outer_only"
            assert profile["brim_width"] == "10" and profile["brim_object_gap"] == "0"
            assert profile["enable_support"] == "0"


def test_panel_preset_overrides():
    # Keep the mesh marker so this check runs without the CAD build.
    with ZipFile(creality.assets/"templates.zip") as templates:
        jobs = {name:objects for name,_,objects in creality.projects(templates,{},True)}

        def archive(name):
            data = creality.project(name,jobs[name],templates,{"panel":b"<mesh/>"})
            with ZipFile(BytesIO(data)) as project:
                return {path:project.read(path) for path in project.namelist()}

        original = archive(creality.panel)
        grille = archive(creality.grille)
        travel = archive(creality.travel3)

    filament = "Hyper ABS - Panel Travel 3mm @Creality K2 Plus 0.4 nozzle"
    for path in ("Metadata/project_settings.config","Metadata/filament_settings_1.config"):
        expected = json.loads(original[path])
        expected.update(filament_settings_id=[filament],filament_retraction_minimum_travel=["3"])
        if path.endswith("filament_settings_1.config"):
            expected["name"] = filament
        assert json.loads(travel[path]) == expected
        travel[path] = original[path]
    assert original == travel

    profile = "X10SDV Grip 02 Panel Grille Gyroid 0.20mm Strength @Creality K2 Plus 0.4 nozzle"
    for path in ("Metadata/project_settings.config","Metadata/process_settings_1.config"):
        expected = json.loads(original[path])
        expected.update(only_one_wall_first_layer="1",filter_out_gap_fill="1.5",print_settings_id=profile)
        if path.endswith("process_settings_1.config"):
            expected["name"] = profile
        assert json.loads(grille[path]) == expected
        grille[path] = original[path]
    assert original == grille


@pytest.mark.parametrize("names",[(),(creality.panel,creality.travel3),(creality.panel,creality.grille)])
def test_require_original_panel_template(names):
    with ZipFile(BytesIO(),"w") as templates:
        for name in names:
            templates.writestr(f"{name}/3D/Objects/panel_1.model",b"")
        with pytest.raises(ValueError,match="original panel template"):
            creality.projects(templates,{},True)


def test_preserves_edited_copy(tmp_path):
    edited = tmp_path/ramp
    edited.write_bytes(b"local project")
    result = subprocess.run([sys.executable, root/"tools/creality.py", "--out", tmp_path],
                            capture_output=True, text=True)
    assert result.returncode != 0 and ramp in result.stderr
    assert edited.read_bytes() == b"local project"
    assert list(tmp_path.iterdir()) == [edited]


def test_preserves_archive_bytes_across_platforms(tmp_path,monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(sys,"platform","win32")
        creality.rebuild(tmp_path,False)
    stamp = (tmp_path/ramp).stat().st_mtime_ns
    creality.rebuild(tmp_path,False)
    assert (tmp_path/ramp).stat().st_mtime_ns == stamp


def test_missing_release(tmp_path,monkeypatch):
    monkeypatch.setattr(creality,"out",tmp_path)
    with pytest.raises(FileNotFoundError,match="make release"):
        creality.rebuild(tmp_path/"projects",True)
    assert not (tmp_path/"projects").exists()


def test_incomplete_fit_kit(tmp_path,monkeypatch):
    with ZipFile(tmp_path/"coupons.zip","w") as kit:
        kit.writestr("README.md",b"No meshes")
    monkeypatch.setattr(creality,"root",tmp_path)
    with pytest.raises(ValueError,match="Incomplete mesh set"):
        creality.rebuild(tmp_path/"projects",False)
    assert not (tmp_path/"projects").exists()


@pytest.mark.parametrize("change,error",[
    ("missing","project list"),
    ("renamed","project list"),
    ("duplicate","project list"),
    ("path","Invalid project name"),
    ("extension","Invalid project name"),
    ("checksum","differs"),
])
def test_reject_bad_manifest(tmp_path,monkeypatch,change,error):
    shutil.copyfile(creality.assets/"templates.zip",tmp_path/"templates.zip")
    lines = (creality.assets/"SHA256SUMS").read_text().splitlines()
    if change=="missing":
        del lines[-2]  # Even a missing enclosure job must be caught in a trials-only run.
    elif change=="renamed":
        lines[-1] = lines[-1].replace(ramp,"unknown.3mf")
    elif change=="duplicate":
        lines.append(lines[0])
    elif change=="path":
        lines[-1] = lines[-1].replace(ramp,"../"+ramp)
    elif change=="extension":
        lines[-1] += ".txt"
    else:
        lines[-1] = "0"*64+"  "+ramp
    (tmp_path/"SHA256SUMS").write_text("\n".join(lines))
    monkeypatch.setattr(creality,"assets",tmp_path)
    with pytest.raises(ValueError,match=error):
        creality.rebuild(tmp_path/"projects",False)
    assert not (tmp_path/"projects").exists()
