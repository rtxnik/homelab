# K2 Plus print card

**Start with the paper templates and the fit kit.** The CAD and slices have been checked. This revision has no recorded physical fit, layer adhesion, temperature or endurance results. Print the large base last.

Use the same spool, drying procedure, printer and slicer settings on the samples and the final parts. Record them on page 5 of `rear-template.pdf`. Hyper ABS is the calibrated material. Do not substitute PLA in the warm rack. Changing material or process requires another fit test.

## Creality Print

| Setting | Use for every file |
|---|---|
| Printer | `Creality K2 Plus 0.4 nozzle` |
| Process | `0.20mm Strength @Creality K2 Plus 0.4 nozzle` |
| Filament | `Hyper ABS @Creality K2 Plus 0.4 nozzle` in CFS 1C |
| Plate | Textured PEI, clean and prepared for ABS |
| Layer | 0.20 mm including first layer, no adaptive layers |
| Shell | 6 wall loops, 5 top and **5 bottom** layers, 30% sparse infill |
| Geometry | Millimetres, 100%, no extra XY, hole or shrink correction on top of the calibrated preset |
| Support | Off everywhere, no raft. Keep each exported bed face. |
| Brim | Outer only, 10 mm wide with 0.20 mm object gap on the five large pieces. None on the kit or bridge. |

Use the local Hyper ABS temperature profile. The reference OrcaSlicer run reported 260 °C nozzle, 80 °C bed and 50 °C chamber. Check the spool label, [material sheet](https://3d.nice-cdn.com/upload/file/TDS_hyper_ABS_EN_.pdf#page=2) and [Creality chamber guide](https://www.creality.com/blog/k2-series-chamber-temperature-setting-guide). These are recorded check settings, not a measured optimum for this spool. Stabilize the chamber before printing, keep the enclosure closed and follow the manufacturer's ventilation instructions. Avoid drafts during cooling.

## Plates

Import the STL **or** the geometry-only 3MF. The 3MF files contain no machine commands or preset overrides. Select the presets above, check the orientation below and slice locally. An STL and its matching 3MF are the same part. Do not print both.

| Part | Bed face and orientation | Size X × Y × Z, mm | Brim |
|---|---|---:|---|
| `fit-kit.3mf` | Six separate items together, print by layer. Keep labels up. | Maximum Z 32.6 | None |
| `jaw` / A | Flat bar down, both cheeks upright | 152.5 × 20 × 32.6 | None |
| `gauge` / A2 | Flat bar down, short ends upright | 146 × 14 × 26 | None |
| `shield` / B | Flat inside down, ledge up | 200 × 94 × 11.6 | None |
| `insert` / C1–C3, D, E | Pad down, bosses and nut column up | 79 × 34 × 20 | None |
| `strap` / 4, C, 3 | Flat face down, stepped seats up | 102 × 20 × 4 | None |
| `bridge` | Two rectangular nut pockets open upwards | 38.05 × 22 × 20 | None |
| `rear` | Flat inside down, clip relief and PCIe ledge up | 208 × 128.4 × 11.6 | Outer |
| `deck` | Bearing face down, jaws upright | 199 × 162 × 32.6 | Outer |
| `panel` | Inside down, countersinks up | 252 × 132.5 × 4 | Outer |
| `lid` | Inside down, countersinks up | 208 × 239 × 3.6 | Outer |
| `base` | Continuous floor down, open ends and top | 208 × 237 × 128.4 | Outer |

If the importer combines the kit into one mesh, load the six individual STLs instead. Keep **one** bridge for the final assembly. Centre each large part by itself. Check the plate preview including brim and any slicer exclusion zones.

## Before spending a spool

1. Print the paper templates at actual size and follow [the fit record](coupons.md). Dry the filament as its supplier specifies. Confirm feed from CFS 1C to the nozzle and consistent extrusion. Stop on popping, gaps, peeling corners or splits.
2. Look at the first layer, inside the nut slots, around every pilot and at the top of each horizontal opening. Reject floating islands, filled pockets or support material. The 45° crowns may have short closing bridges. The upright base has no suspended cage shelf.
3. Let the print and plate cool fully. Release the plate first. Cut the brim away in short sections with the part supported on the bench. Never peel it off by pulling on a wall, rib, clip band or boss.
4. Reject layer splits, rocking, bowed seats or delamination. Check with a straightedge and a dry assembly before inserting hardware. Do not straighten a warped part with screws. If a profile change is necessary, repeat the affected samples.

The release check uses OrcaSlicer and `Hyper ABS @K2 Plus-all` with normal automatic support detection **on**. Packaging fails on any generated support, warning, layer mismatch or missing part. It also checks straight extrusion paths on both walls, all five deck ribs and the bridge. This does not test layer bonding. Reslice in Creality Print and inspect its preview before sending a job.
