# K2 Plus print card

**Start with the paper templates and the two-layer trial.** Small parts detached on the original six-part plate. Retire that job and its saved G-code. The cause is unknown. The new settings need a physical check. Print the large base last.

Use the same spool, drying procedure, printer and slicer settings on the samples and the final parts. Record them on page 5 of `rear-template.pdf`. Hyper ABS is the calibrated material. Do not substitute PLA in the warm rack. Changing material or process requires another fit test.

## Creality Print

| Setting | Use for every file |
|---|---|
| Printer | `Creality K2 Plus 0.4 nozzle` |
| Process | `0.20mm Strength @Creality K2 Plus 0.4 nozzle` |
| Filament | `Hyper ABS @Creality K2 Plus 0.4 nozzle`. Match the CFS slot to the actual spool for this job. |
| Plate | Textured PEI, clean and prepared for ABS |
| Layer | 0.20 mm including first layer, no adaptive layers |
| First layer | 0.50 mm width, 20 mm/s contours, 25 mm/s infill, 500 mm/s² print acceleration, travel at 30% of normal speed |
| Shell | 6 wall loops, 5 top and **5 bottom** layers, 30% gyroid infill |
| Geometry | Millimetres, 100%, no extra XY, hole or shrink correction on top of the calibrated preset |
| Support | Off everywhere, no raft. Keep each exported bed face. |
| Brim | Outer only, 10 mm wide, 0 mm object gap and 0 mm elephant foot compensation on all jobs |

Use the local Hyper ABS temperature profile. The reference OrcaSlicer run reported 260 °C nozzle, 80 °C bed and 50 °C chamber. Check the spool label, [material sheet](https://3d.nice-cdn.com/upload/file/TDS_hyper_ABS_EN_.pdf#page=2) and [Creality chamber guide](https://www.creality.com/blog/k2-series-chamber-temperature-setting-guide). These are recorded check settings, not a measured optimum for this spool. Stabilize the chamber before printing, keep the enclosure closed and follow the manufacturer's ventilation instructions. Avoid drafts during cooling.

## After a failed print

1. Stop the job. Let the machine cool and switch off power before checking the nozzle, heater and plate. If solid plastic surrounds the heater or wires, leave it in place and resolve the hotend issue before heating or printing again.
2. Follow the [Creality K2 Plus adhesion checks](https://wiki.creality.com/en/k2-flagship-series/k2-plus/non-stick-platform). Degrease the cool plate with a suitable residue-free cleaner and let it dry. Check the nozzle, verify the actual spool and select Print Calibration before the trial.
3. Centre `first-layer` alone. This is the bottom 0.40 mm of the bridge. Expect two layers, a clear slot and an attached outer brim on layer one only. In the OrcaSlicer check, 0.15 mm elephant foot compensation left a gap even at zero brim spacing. Inspect the junction in Creality Print.
4. Watch both layers. Stop if the first lines drag, separate or lift, or the nozzle scrapes. Record when and where the fault started. Photograph the cooled underside and plate before cleaning. Avoid guessing a Z offset.
5. If both layers stay flat, print `bridge` alone and watch for later corner lift. A short trial checks local adhesion only. Check every job, including the edges of larger parts. Inspect the cooled lower edge for flare before using a part as a gauge.

## Geometry kit plates

Import the STL **or** the geometry-only 3MF. The 3MF files contain no machine commands or preset overrides. Select the presets above, check the orientation below and slice locally. An STL and its matching 3MF are the same part. Do not print both.

| Part | Bed face and orientation | Size X × Y × Z, mm | Brim |
|---|---|---:|---|
| `first-layer` | Flat down, slot open. Discard after inspection. | 38.05 × 22 × 0.4 | Outer |
| `bridge` | Two rectangular nut pockets open upwards | 38.05 × 22 × 20 | Outer |
| `strap` / 4, C, 3 | Flat face down, stepped seats up | 102 × 20 × 4 | Outer |
| `insert` / C1–C3, D, E | Pad down, bosses and nut column up | 79 × 34 × 20 | Outer |
| `jaw` / A | Flat bar down, both cheeks upright | 152.5 × 20 × 32.6 | Outer |
| `gauge` / A2 | Flat bar down, short ends upright | 146 × 14 × 26 | Outer |
| `shield` / B | Flat inside down, ledge up | 200 × 94 × 11.6 | Outer |
| `rear` | Flat inside down, clip relief and PCIe ledge up | 208 × 128.4 × 11.6 | Outer |
| `deck` | Bearing face down, jaws upright | 199 × 162 × 32.6 | Outer |
| `panel` | Inside down, countersinks up | 252 × 132.5 × 4 | Outer |
| `lid` | Inside down, countersinks up | 208 × 239 × 3.6 | Outer |
| `base` | Continuous floor down, open ends and top | 208 × 237 × 128.4 | Outer |

In the geometry kit use **one centred part per job**. Keep one bridge for the final assembly. Check the plate preview including brim and any slicer exclusion zones.

## Optional combined project

The separately built `X10SDV-Grip02-Ramp12-Tests-00-06-K2Plus.3mf` is a Creality Print project with presets. Open it as a project. Keep its seven objects at 100% and leave auto-arrange off. Print by layer with the 12-layer speed ramp. Check the actual Hyper ABS spool, then slice and inspect seven separate outer brims. Watch for lifting or dragging and stop on first contact with a loose part. Sample 00 finishes after two layers while the other six continue. Check the lower walls as well as the underside.

## Before spending a spool

1. Print the paper templates at actual size and follow [the fit record](coupons.md). Dry the filament as its supplier specifies. Confirm consistent extrusion from the selected slot. Stop on popping, gaps, peeling corners or splits.
2. Look at the first layer, inside the nut slots, around every pilot and at the top of each horizontal opening. Reject floating islands, filled pockets or support material. The 45° crowns may have short closing bridges. The upright base has no suspended cage shelf.
3. Let the print and plate cool fully. Release the plate first. Cut the brim away in short sections with the part supported on the bench. Never peel it off by pulling on a wall, rib, clip band or boss.
4. Reject layer splits, rocking, bowed seats or delamination. Check with a straightedge and a dry assembly before inserting hardware. Do not straighten a warped part with screws. If a profile change is necessary, repeat the affected samples.

The geometry kit release check uses OrcaSlicer and `Hyper ABS @K2 Plus-all` with normal automatic support detection **on**. Packaging fails on missing brim extrusion, any generated support, warning, layer mismatch or unexpected object count. It samples brim contact at the front and rear edges on the bed centreline. It also checks straight extrusion paths on both walls, all five deck ribs and the bridge. This does not test layer bonding. Reslice in Creality Print and inspect its preview before sending a job.
