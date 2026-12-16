"""Resolve coupon-based fits once for the chassis and all samples."""
from pathlib import Path
import tomllib


def dimensions():
    values = tomllib.loads(Path(__file__).with_name("config.toml").read_text())
    fit = values["fit"]
    values["jaw_gap"] = values["dock_width"] + 2*fit["FIT-SLIDE"]
    values["bore"] = round(values["insert_od"] + fit["IF-PRESS"], 3)
    values["bore_depth"] = values["insert_length"] + 1.5
    if values["bore"] + 5 > values["post_d"] or values["bore_depth"] > values["pcb_top"]-3.2:
        raise ValueError("Resize the posts and floor for this insert before printing")
    gap = fit["FIT-FREE"]
    values["bezel"] = [round(147.6+2*gap,3),round(42.6+2*gap,3),round(85.1-gap,3)]
    return values
