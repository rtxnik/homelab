"""Resolve coupon-based fits once for the chassis and all samples."""
from pathlib import Path
import tomllib
from math import ceil, floor, sqrt


def dimensions(path=Path(__file__).with_name("config.toml")):
    values = tomllib.loads(path.read_text())
    fit = values["fit"]
    values["jaw_gap"] = values["dock_width"] + 2*fit["FIT-SLIDE"]
    values["bore"] = round(values["insert_od"] + fit["IF-PRESS"], 3)
    layer = values["layer"]
    # Preserve at least the specified melt reservoir. Round the depth up to a layer.
    required = max(7.2,values["insert_length"]+values["pilot_extra_depth"])
    values["bore_depth"] = round(ceil(round(required/layer,6))*layer,3)
    values["bearing"] = round(values["dock_z"] - values["deck_thickness"], 3)
    values["pcb_seat"] = round(values["pcb_top"] - values["pcb_thickness"], 3)
    for key in ("screw_clearance","fan_clearance","sink","switch","led","reset"):
        values[key+"_d"] = round(values[key] + fit["CLR-METAL"], 3)
    values["controls"] = [(*values["switch_at"],values["switch_d"]),
                          (*values["reset_at"],values["reset_d"]),
                          *((x,values["led_z"],values["led_d"]) for x in values["led_x"])]
    tight,af = fit["FIT-TIGHT"],values["nut_af"]
    values["pocket"] = round(values["nut_thickness"] + 2*tight,3)
    values["nut_width"] = round(af+2*tight,3)
    # A 45° roof gains one tight allowance over the thickest nut. Split
    # the vertical clearance across the two nearest printable heights.
    values["nut_roof"] = round(ceil(af/(2*layer))*layer,3)
    values["nut_bottom"] = round(af+tight-values["nut_roof"],3)
    values["nut_end"] = round(af/sqrt(3)+tight,1)
    floor_z = values["bridge_axis"]-af/sqrt(3)-tight
    values["bridge_nut_floor"] = round(round(floor_z/layer)*layer,3)
    values["tab_top"] = round(floor((values["pcb_seat"]-fit["CLR-AIR"])/layer)*layer,3)
    values["tongue_height"] = round(values["blade_height"]-values["blade_body"],3)
    boss = min(values["post_d"], values["boss_min_d"])
    if (values["bore"] + 5 > boss or values["insert_od"]*2 > boss
            or values["insert_od"] <= values["screw_clearance_d"]
            or values["bore_depth"] > values["pcb_seat"] - values["pilot_floor_min"]):
        raise ValueError("Check boss size, screw clearance and floor for this insert")
    values["rear_y"] = values["depth"]-values["rear_depth"]
    # C → B → PCIe slot, then from the card's primary side to its notch.
    values["pcie_center"] = round(values["board"][0][0]-45.72+47.29,3)
    card_x = values["pcie_center"]-values["hba_pcb"]/2
    values["hba_left"] = round(card_x-values["hba_primary"],3)
    values["hba_width"] = round(values["hba_primary"]+values["hba_pcb"]+values["hba_secondary"],3)
    values["blade_left"] = round(card_x-values["hba_notch"]-values["notch_offset"],3)
    values["bracket_x"] = round(values["blade_left"]+values["blade_width"]/2,3)
    x = values["deck_x"]
    front,back = values["deck_y"]
    values["bridge_left"] = -values["width"]/2+values["wall"]+fit["FIT-TIGHT"]
    values["bridge_bolts"] = [values["bridge_y"]+s*values["bridge_pitch"]/2 for s in (-1,1)]
    values["feet"] = [(-x,front),(x,front),(x,back)]
    values["bend_y"] = values["rear_y"]-values["blade_thickness"]/2
    values["flange_left"] = round(values["blade_left"]-values["flange_offset"],3)
    # Two removable interfaces stack up at the bezel (tray and front panel).
    gap = 2*fit["FIT-FREE"]
    width,height,_ = values["bezel_size"]
    values["bezel"] = [round(width+2*gap,3),round(height+2*gap,3),
                       round(values["dock_z"]-values["bezel_drop"]-gap,3)]
    return values
