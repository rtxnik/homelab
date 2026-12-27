# X10SDV · 3U storage server

![Exploded case and view of the card bay](assembly.png)

**Reinforced fit trial for the DeskPi RackMate T2.** The enclosure uses a 4 mm pan, a removable ribbed deck and a separate rear plate. All six parts print in their exported orientation without supports on the checked K2 Plus profile. The front ears locate the unit in U2–U4. **Support the entire floor on an independently rated metal shelf in U1.**

[Download the geometry kit](coupons.zip?raw=true) · [Creality Print projects](creality/README.md) · [Five A4 templates and checks](rear-template.pdf) · [Record the fit](docs/coupons.md) · [View the rack offline](../viewer.zip?raw=true)

## Recover the Creality Print 7.3 projects

Run `make -C rack/x10sdv creality` from the repository root. Python 3.12 and the committed kit are enough. In `rack/out/x10sdv/creality/`, open **one** option as a project.

- **Grip 02** has separate files 00–06. Start with 00 to check adhesion before risking the other parts.
- **Ramp12** puts all seven tests on one plate and increases speed over 12 layers. Keep the saved layout. The two-layer sample prints alongside the other parts. One loose part can spoil the whole plate.

See the [print record and project checks](creality/README.md) before slicing. Use `make -C rack/x10sdv -j2 creality-all` with the CAD tools below to recover the enclosure projects as well. **Hold panel 09.** [FO0528 recurred with the Grille process](creality/README.md#panel-09-after-fo0528).

## Before the long print

1. Print the PDF at actual size and check **both** 100 mm lines. Compare the real shield and port field, rail pitch, board, card and drive cage. Verify the actual insert drawing.
2. For the geometry kit, unzip the files. Apply the [K2 Plus settings](docs/printing.md) to `first-layer.3mf` in Creality Print and watch both layers. If the trial stays flat, print `bridge` alone. Continue with one part per job. Check the jaws, shield, bracket, vertical inserts, end nuts and side bolts. Save the bridge if it passes.
3. Confirm the results in [the fit record](docs/coupons.md). Print the rear and deck first. Hold the panel until the feed issue is resolved. Check the lid before printing the large base last. Check the mating parts after they cool. Use the [parts list](docs/BOM.md) and [assembly order](docs/assembly.md).

![Planned installation on the T2](installed.png)

The body measures 208 × 240 mm, allowing 2 mm on each side of a 212 mm opening. The face is 252 × 132.5 × 4 mm. Total nominal depth including the face and card ledge is 252.6 mm, before controls, guards or cables. The rack inventory shows a plan. No equipment is marked installed.

The design targets the X10SDV Mini-ITX family, an ICY DOCK MB038SP-B, a low-profile single-slot **internal-port** HBA and two 60 × 15 mm exhaust fans. Board details, the real card and bracket, shield fit, lead routing, insert dimensions, fan hardware and shelf height still need a physical check. Small parts detached in the original six-part job. The new process still needs a physical trial and fit, thermal and endurance checks.

## Rebuild locally

Use the installed agents-cad tools with build123d, trimesh, Pillow, VTK and DejaVu Sans. The test runner uses uv and pytest 9.2.0 in the ignored local environment. From this directory run `make -j2 verify` for geometry, assemblies, drawings and tests, or run the entire process once with

```sh
make -j2 release
```

The release target verifies the CAD, renders twelve meshes, checks twelve individual STL jobs in OrcaSlicer and round-trips each geometry-only 3MF. It creates local archives only. It publishes no release and sends no printer commands.

| Output | Use |
|---|---|
| `coupons.zip` | Two-layer trial and six separate parts in 3MF and STL, templates and measurement instructions |
| `../out/x10sdv/x10sdv-print.zip` | Case, samples, settings, hardware, illustrated assembly, slicer estimates and SHA-256 manifest |
| `../out/x10sdv/x10sdv-fit.zip` | Same print files plus STEP solids, assemblies, verification specs, source dimensions, render and slice reports |
| `../out/x10sdv/verify.txt` | Complete CAD reports. Open `system.step` for the internal layout and `installed.step` for the rack. |

Run `../build.sh` to update the rack pictures and viewer when the model changes. [config.toml](config.toml) supplies the dimensions and calibrated fits. [devices.toml](devices.toml) contains provisional component envelopes. The cosmetic controls, trays, fan blades and heatsink fins in the rack picture serve only for illustration.

[Drawing references and decisions](docs/research.md) · [Original OBJ audit](docs/parity_report.md) · [Print exceptions](docs/dfm_exceptions.md) · [Changes](CHANGELOG.md)
