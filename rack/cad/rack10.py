"""Millimetres. X right, Y into the rack, Z up. U1 starts at the bottom."""
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]
T2 = tomllib.loads((ROOT / "t2.toml").read_text())


def elevation(unit):
    return T2["first_u"] + (unit - 1) * T2["pitch"]


def holes():
    for u in range(1, T2["units"] + 1):
        for offset in T2["offsets"]:
            yield elevation(u) + offset


def inventory(path=ROOT / "inventory.toml"):
    layouts = tomllib.loads(path.read_text())
    for mode in ("current", "planned", "demo"):
        occupied = set()
        for item in layouts[mode]:
            if not isinstance(item.get("name"), str) or not item["name"].strip():
                raise ValueError(f"{mode}: each device needs a name")
            start, count = (item["u"] - 1) * 2, item["height"] * 2
            if not (start >= 0 and count > 0 and start + count <= T2["units"] * 2
                    and start % 1 == 0 and count % 1 == 0):
                raise ValueError(f"{mode}: invalid U range for {item}")
            slots = set(range(int(start), int(start + count)))
            if slots & occupied:
                raise ValueError(f"{mode}: overlapping U range for {item}")
            occupied.update(slots)
            if item["kind"] not in ("blank", "patch", "vent", "shelf", "case"):
                raise ValueError(f"Unknown device type: {item}")
            if item["kind"] == "case" and not (0 < item["width"] <= T2["opening"]
                                               and 0 < item["depth"] <= T2["depth"]):
                raise ValueError(f"Outside the rack envelope: {item}")
            item["bottom"] = elevation(item["u"])
            item["mm"] = item["height"] * T2["pitch"]
    return layouts
