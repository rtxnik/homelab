"""Reject a return to grouped jobs and detached or missing brims."""
import json
from pathlib import Path
import sys

import numpy as np
import pytest
from build123d import Mesher

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import models
import pack


@pytest.mark.parametrize("labels,shift,error",[
    (["first-layer","extra"],0,"one build object"),
    (["other"],0,"changed in 3MF"),
    (["first-layer"],5,"centred part"),
])
def test_reject_wrong_plate(tmp_path,monkeypatch,labels,shift,error):
    source = Mesher()
    source.model.QueryReader("stl").ReadFromFile(str(models.out/"first-layer.stl"))
    objects = source.model.GetMeshObjects()
    assert objects.MoveNext()
    mesh = objects.GetCurrentMeshObject()
    monkeypatch.setattr(models,"out",tmp_path)
    plate = Mesher()
    size = np.array([38.05,22,.4])
    for i,label in enumerate(labels):
        models.on_plate(plate,label,mesh,(350-size[:2])/2+shift+i*60)
    with pytest.raises(ValueError,match=error):
        models.save(plate,"first-layer",mesh.GetTriangleCount(),size)


@pytest.mark.parametrize("brim,objects,error",[
    ({},"first-layer","missing brim extrusion"),
    ({"Brim":0},"first-layer","missing brim extrusion"),
    ({"Brim":.27},"first-layer extra","one object"),
])
def test_reject_bad_slice(tmp_path,monkeypatch,brim,objects,error):
    monkeypatch.setattr(pack,"out",tmp_path)
    folder = tmp_path/"slice/first-layer"
    folder.mkdir(parents=True)
    plate = dict(support_g=0,features_g=brim,max_z_mm=.4,layers=2,weight_g=.69,gcode="trial.gcode")
    (folder/"first-layer.slice.json").write_text(json.dumps(dict(plates=[plate],warnings=[])))
    header = "".join(f"EXCLUDE_OBJECT_DEFINE NAME={name}.stl_id_{i}_copy_0\n"
                     for i,name in enumerate(objects.split()))
    (folder/"trial.gcode").write_text(header+"\n"*65536)
    with pytest.raises(ValueError,match=error):
        pack.verify_plate("first-layer",.4)
