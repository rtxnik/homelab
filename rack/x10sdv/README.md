# X10SDV · 3U storage server

![X10SDV case and planned placement](installed.png)

**Fit candidate.** The RackMate T2 layout reserves U2–U4 for the enclosure and U1 for an independent metal support. The chassis is 208 × 240 mm, leaving 2 mm on either side of the nominal opening. The front panel is 252 × 132.5 × 4 mm. Verify the actual rail pitch and shelf height before ordering hardware.

[Download the coupon kit](coupons.zip?raw=true) · [Rear template](rear-template.pdf) · [Open the print record](docs/coupons.md) · [Offline rack viewer](../viewer.zip?raw=true)

Print the template at actual size. Confirm the 100 mm bar. Check the IO shield and measure the port edges. Measure the inserts before printing C. Test A with A2, then the metal cage. Check B with the real shield. Record results before printing the full enclosure.

- [Parts and fasteners](docs/BOM.md)
- [Assembly and load limits](docs/assembly.md)
- [Print settings](docs/printing.md)
- [Drawing references and decisions](docs/research.md)
- [OBJ audit and differences](docs/parity_report.md)
- [Print exceptions](docs/dfm_exceptions.md)

## Reproduce

Use the installed agents-cad tools with build123d, trimesh, Pillow, VTK and DejaVu Sans. The test runner uses uv to install pytest 9.2.0 only into the ignored local test environment. From this directory:

```sh
make -j3 verify
make -j2 release
```

The second command repeats verification, renders the seven printable meshes and slices them with OrcaSlicer. It writes the local fit archive to `../out/x10sdv/x10sdv-fit.zip`. No publication or tagging occurs. Run `../build.sh` to rebuild the rack and refresh the offline viewer and pictures. Each STEP sits next to its generated verification TOML and log. Open the system STEP for the internal layout and installed STEP for the rack assembly.

The STEP model uses X right, Y rearward from the front mounting plane and Z up. The case generator reads [config.toml](config.toml). [devices.toml](devices.toml) contains simplified keep-outs. The tray hardware, LEDs, blades and heatsink fins in the picture are cosmetic. The real HBA, harnesses, plug removal paths, fan guards and support brackets require physical checks. The inventory is a plan. No equipment is marked installed.
