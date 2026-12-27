# X10SDV · Creality Print 7.3

The December 2026 print trial has two options. **Grip 02** separates the seven tests so a loose part cannot spoil another job. **Ramp12** prints the same seven objects together. Open the chosen 3MF as a project, retain the presets and placement, check the actual Hyper ABS spool and inspect the slice locally. Follow the [printer checks](../docs/printing.md) before trying either option.

## Recover the projects

Run this from the repository root with Python 3.12. It needs only the standard library and the files in this checkout.

```sh
python3 rack/x10sdv/tools/creality.py
```

Look in `rack/out/x10sdv/creality/`. The file for one shared plate is **`X10SDV-Grip02-Ramp12-Tests-00-06-K2Plus.3mf`**. The seven numbered files are the individual jobs. Keep local edits in a different directory or pass `--out DIR`. The command preserves existing files and stops if a project differs.

To recover all 15 projects, including the enclosure and all three versions of panel 09, use the [CAD build environment](../README.md#rebuild-locally). Run `make -C rack/x10sdv -j2 creality-all`. If you have already run `make release` in that directory, run `python3 rack/x10sdv/tools/creality.py --all` from the repository root.

## Panel 09 after FO0528

**Hold panel 09.** [FO0528](https://wiki.creality.com/en/printers-general-documents/FO0528) recurred 27 minutes into the Grille job on layer 1 of 20. Manual extrusion worked afterwards. That confirms flow during the check only. The CFS raises this alert when the G-code requests more filament and the hub outlet wheel registers no movement.

Two earlier attempts also raised FO0528 on layer one. The second reached 20/20 on screen but deposited only one layer. The printer also reported [FO2845](https://wiki.creality.com/en/printers-general-documents/FO2845) and [TC2841](https://wiki.creality.com/en/printers-general-documents/TC2841). The owner removed jammed filament from the extruder. The cause of the latest pause remains open. Save the job G-code and [printer log](https://wiki.creality.com/en/k2-flagship-series/k2-plus/export-log) for diagnosis. After unloading, [inspect at least 2 m of filament for pits](https://wiki.creality.com/en/printers-general-documents/grinding-filament) and check the spool and tube for resistance.

For an offline comparison, start a new Creality Print project and import `case/panel.stl` from `x10sdv-print.zip`. Select the K2 Plus 0.4 mm nozzle, Textured PEI, Hyper ABS and the built-in [0.20mm Strength preset](https://raw.githubusercontent.com/CrealityOfficial/CrealityPrint/v7.3.0/resources/profiles/Creality/process/0.20mm%20Strength%20%40Creality%20K2%20Plus%200.4%20nozzle.json). Slice without sending the job. Stock first-layer wall and infill speeds are 60 and 105 mm/s. All three panel projects use 20 and 25 mm/s and a 10 mm outer brim. The effect on feed reliability is unknown.

### Creality Print comparison

Creality Print 7.3.0 on Linux sliced the three complete projects with their embedded settings. Each retraction counts once, including any wipe moves. The counts exclude the start routine.

| Panel project | Layer 1 retractions | During gap fill on layer 1 | During gap fill on layer 20 |
|---|---:|---:|---:|
| Original Grip 02 | 1,306 | 701 | 629 |
| Travel3 | 883 | 311 | 270 |
| Grille | 522 | 0 | 0 |

On the original, the two gap-fill sequences on layer one deposited only 43 mm of filament while retracting 561 mm in total. Those commands move short sections of filament back and forth repeatedly. Travel3 raised the minimum travel before retraction from 1 to 3 mm. Grille keeps the original 1 mm threshold and 0.8 mm retraction length.

Grille uses one wall on layer one and filters gap fills shorter than 1.5 mm throughout. Its first layer still has 222 retractions on outer walls and 300 on the bottom surface. The local slice requests 260 °C during layer one and contains no command to pause or lower the nozzle to 140 °C there. The printer showed 140 °C while paused. The exact G-code sent to the printer was unavailable.

Grille sliced to 20 layers, 73.37 g and 3 h 58 min. All 20 layers retained the outer wall paths. The brim and inner walls above layer one also matched. The estimates in the table below use the original projects.

## What to check on the printer

The retired six-object job lost small parts. The photos also show rough lower walls with regular lines above. The band appeared to span about 10–12 layers. Its cause remains unknown. Record the cooled underside, edge height, first sign of lifting and hardware fit in the [fit record](../docs/coupons.md). The two-layer sample alone cannot test a defect farther up the wall.

Both options use the K2 Plus 0.4 mm nozzle, Textured PEI, Hyper ABS, 0.20 mm layers, six walls, five top and bottom layers and 30% gyroid. The first layer uses 20 mm/s walls, 25 mm/s infill, 500 mm/s² acceleration and 30% travel speed. The outer brim is set to 10 mm with zero gap and zero elephant foot compensation. The profile requests 260 °C nozzle, 80 °C bed and 50 °C chamber. Check the actual temperatures. Supports are off.

**Ramp12 only** sets `slow_down_layers` to 12. In the OrcaSlicer check, long outer walls ran at 20, 26.7 and 33.3 mm/s on layers 1–3 and reached 100 mm/s on layer 13. Grip 02 reaches 100 mm/s on layer 2. The ramp adds about 36 minutes to the same layout. There is no stop after 00. Watch all seven brims and stop if any edge lifts or a part moves.

## Plan the print

The coordinates apply to Ramp12. The mass and time estimates are for separate Grip 02 jobs, rounded from OrcaSlicer 2.5.3. Check the preview in Creality Print for the actual job.

| Job | Part | Ramp12 centre X, Y (mm) | Layers | Mass (g) | Time (h:mm) |
|---|---|---:|---:|---:|---:|
| 00 | Two-layer bridge footprint | 235, 189 | 2 | 0.69 | 0:17 |
| 01 | Bridge, keep if it passes | 170, 189 | 100 | 11.36 | 0:43 |
| 02 | Strap | 261, 242 | 20 | 6.21 | 0:31 |
| 03 | Insert C1–C3, D, E | 84, 189 | 100 | 13.77 | 0:54 |
| 04 | Jaw A | 111, 288 | 163 | 12.92 | 1:08 |
| 05 | Gauge A2 | 111, 242 | 130 | 11.11 | 0:56 |
| 06 | Shield B | 175, 97 | 58 | 15.58 | 1:01 |
| 07 | Rear | — | 58 | 34.92 | 1:44 |
| 08 | Deck | — | 163 | 74.67 | 2:50 |
| 09 | Panel | — | 20 | 72.78 | 4:06 |
| 10 | Lid | — | 18 | 129.03 | 5:39 |
| 11 | Base | — | 642 | 467.63 | 15:51 |

Use the single-part process for 07, 08, 10 and 11. Keep 09 on hold. Check the affected samples with that process before committing to the enclosure. Keep the full-depth metal support under the case.

## Verification record

OrcaSlicer 2.5.3 estimated **4 h 09 min and 71.17 g** for Ramp12, with 163 layers up to 32.60 mm. It estimated about 64 minutes for layer one after preparation. The calculation uses a verification copy. The five machine and filament command templates, cut retraction and chamber control flag were adapted for OrcaSlicer in that copy only. The Creality projects retain the vendor settings. Creality Print preview, physical adhesion, fit and strength remain unverified.

- Strict lib3mf reading found seven oriented manifold meshes, 59,462 triangles and no warnings. The maximum coordinate difference from the source STLs was below 0.00001 mm.
- The first layer had seven brims. At each centre X, the front and rear brim paths touched the outer wall at nominal bead width. The smallest separation between brim bounding boxes was 7.67 mm. The nearest bed edge was 25.59 mm away.
- A second slice from STL at the same seven positions with automatic support detection enabled gave 0 g of supports and no warnings. It matched the layer count and mass to 0.01 g. The bridge passed 90 wall sections.

## Archive layout

[templates.zip](templates.zip) holds Creality Print 7.3.3 profile data under `shared/`, plus original thumbnails, placement and XML per job. Each object has an empty `<mesh/>` marker. The archive contains no triangles or sliced print jobs. The profiles include the vendor start, end and filament commands. The builder does not execute them.

The first five ZIP entries come from the shared Grip 02 settings. The builder restores the Ramp12 process name and speed ramp in both the process and project settings for the combined job. It preserves the original member order and ZIP headers.

The builder centres meshes from [coupons.zip](../coupons.zip) or the local `x10sdv-print.zip`, restores each project's transforms and checks [SHA256SUMS](SHA256SUMS) before writing anything. These hashes identify the original 12 individual files, the December 19 Ramp12 download and both panel variants. Both reuse the original panel template. Travel3 changes the filament preset and Grille changes the process preset. The project settings carry the same changes. Changing geometry, settings or ZIP compression can change the bytes. The reference environment used CPython 3.12.16 and zlib 1.4. If a hash fails, compare the project with the archived trial before accepting a new revision.
