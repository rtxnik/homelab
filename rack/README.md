# DeskPi RackMate T2

[X10SDV 3U case, print coupons and shield template](x10sdv/)

![Current rack at left and the planned server at right](current.png)

[Download the offline viewer](viewer.zip?raw=true), unzip it and open `index.html` in a WebGL 2 browser. Drag to orbit, zoom with the wheel and hide the sides or top to see inside. The page makes no network requests.

## Record equipment

Edit [inventory.toml](inventory.toml). Each list is a complete layout. The picture shows `current` on the left and `planned` on the right. An empty list means no devices have been recorded. Use `planned` for alternatives and `demo` to explore an example. The example does not identify the owner's kit.

A placeholder spanning U2 through U4 would look like this:

```toml
current = [
  { name = "Storage", kind = "case", u = 2, height = 3, width = 208, depth = 240 },
]
```

Units start at 1 at the bottom. Positions and heights use half-unit increments. The other kinds are `blank`, `vent`, `patch` and `shelf`.
The layout check reserves the full width of each occupied slot and bounds case bodies to 212 × 260 mm. It cannot check cables, connectors, rear overhang, mounting hardware or loads. The planned X10SDV uses its exported STEP with cosmetic controls and trays. Other entries use visual envelopes. The rack-only STEP and GLB describe the empty frame.

## Geometry and evidence

[DeskPi's DP-0048 specifications](https://wiki.deskpi.com/rackmate/rackmate-t2/) and [dimension drawing](https://wiki.deskpi.com/assets/images/DP-0048-02-796d8abdba501726c5836b7c6b66a5fa.jpg) give a 281 × 260 mm footprint, 596 mm chassis, 629 mm overall height and 212 mm opening.
[The illustrated package](https://cdn.shopify.com/s/files/1/0460/0325/7500/files/DP-0048-A_-04_9b58cb8d-a554-4bf5-832a-757f8c5d8dde.jpg?v=1767596713) includes two vented blanks, two solid blanks, one 12-port panel, 0.5U and 1U shelves, two fan plates and hardware. Contents vary by version.

[t2.toml](t2.toml) separates published dimensions from assumptions. [rack10.py](cad/rack10.py) uses millimetres, X right, Y from the front into the rack, Z up from the feet. The front mounting plane is Y = 0 and X = 0 bisects the opening.

**Measure before designing ears.** Confirm the 236.52 mm rail pitch from the rack brief, the first hole centre above the table, bore and usable depth on the actual T2. The drawing's 239 mm callout lacks a clear hole datum. The model assumes a universal 44.45 mm pattern, plain bores, simplified extrusions, symmetric vented decks and estimated handles. Screw heads, bore shading, trim, screen perforations and shelf details are cosmetic. This purchased rack reference is unsuitable for fabrication or load calculations.

## Rebuild

With `agents-cad`, make and uv (pytest runs in an isolated local environment), run from the repository root:

```sh
rack/build.sh
scripts/check.sh
```

Commit the inputs with both `rack/current.png` and `rack/viewer.zip`. The standard-library check (Python 3.11+) validates inventory, tests rack coordinates and checks input fingerprints on both files. It does not run CAD in CI.

The build generates one local STEP and verify TOML per unique part and a labelled assembly under `rack/out/`. Repeated instances share their part spec. Each spec must pass before the preview updates. Inspect `out/*.log` for the reports, `out/t2.step` for the assembly and `out/t2.glb` for a Y-up model in metres. To recheck the assembly alone, run `agents-cad verify rack/out/t2.toml`. Verification measures the export against the design assumptions. It cannot establish the accuracy of those assumptions.
