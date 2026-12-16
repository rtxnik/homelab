"""Reviewed features of the upright base. New findings must fail verification."""
from itertools import product
import json


def exceptions():
    rows = []

    def support(at, reason):
        rows.append(dict(rule="overhang", at=at, why=reason))

    for side in (-1,1):
        for z in (9,109.5):
            support([side*97.5,5,z],"Support the front mounting pad from below")
        for z in (18.15,118.65):
            support([side*99,3.6,z],"Short horizontal insert pilot crown, clear before setting")
        for y,z in product(range(30,201,34),(44.25,64.25)):
            support([side*102.5,y,z],"28 mm side slot bridge, inspect for sag")
        for y in (18,120,230):
            support([side*97.91,y,118.4],"Support the lid boss underside")
    for at in [[5.6,239.4,51.59],[5.6,237.9,54.59],[94,238.5,55]]:
        support(at,"Support the rear cutout and remove support before shield fit")
    for x,z in product((-60,-10,5,55),(72.06,122.06)):
        support([x,238.5,z],"Clear the crown of the horizontal fan fastener")
    for x in (-35,30):
        support([x,238.5,120.57],"Support the round fan roof, a pointed roof would break through the lid")
    for x in (-93.62,77.62):
        support([x,74,82.5],"Support the full cage shelf from the floor")
    for at in [[-84.08,232.63,84],[-83.5,238.5,88]]:
        support(at,"Remove supports from the PCIe ledge and bracket slot")
    for y in (52.35,131.55):
        for x,z in product((-89.75,57.75),(96.94,108.74)):
            support([x,y,z],"Short M3 crown, check against jaw coupon")
        for x,z in product((-90.75,58.75),(98.19,109.99)):
            support([x,y,z],"One millimetre counterbore crown, inspect with coupon screw")
    for levels,reason in [
        ([2.15,9.35],"Preserve PCB stack and insert depth in STEP, check 0.05 mm rounding on coupon"),
        ([4.14,7.14,51.59,54.59],"ATX shield datum, trial clips before production"),
        ([39.75,44.25,59.75,64.25],"Vent edges round by 0.05 mm without changing the fan pattern"),
        ([82.5,85.5,109.5,111.5,123.5],"Original cage or mounting pad datum, check half-layer rounding before assembly")]:
        for z in levels:
            rows.append(dict(rule="off_layer",z=z,why=reason))
    return "".join("\n[[accept]]\n"+"".join(f"{k} = {json.dumps(v)}\n" for k,v in row.items()) for row in rows)
