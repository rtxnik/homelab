# Print review for the reinforced case

Run `make -j2 release` from `rack/x10sdv`. The CAD verifier rejects new findings and obsolete exceptions. No printable part has an accepted overhang, small hole or thin boss. Leave supports off in Creality Print. The verification slices run with automatic detection enabled to catch regressions.

## Layer height

The board seat is at 9.35 and the pilot bottom at 2.15 in both the base and the C sample. A 0.20 mm layer rounds each up by 0.05, preserving the 7.2 depth. These are the two allowed levels in `supports.py`. The 1.2 I/O clip band, 3.6 deck, lid and 81.4 deck seat land on whole layers. The rear window prints in XY. Check its vertical alignment to the real board after cooling.

The other accepted findings apply only to the purchased bezel, metal cage, sheet shims and steel bracket references. Their drawing dimensions, blind holes and flange notch do not appear in the printable set. Keep them out of the slicer.

## Local sections

| Location | Geometry and check |
|---|---|
| Pan | 4 floor and sides, R2 inside the floor, rounded full-height columns, R3 outside corners. No shelf or suspended insert pads. |
| Vertical inserts | 4.8 pilot in at least 10 of solid section. Nominal radial wall ≥2.6, bottom at least 2.15. Check C2 first. |
| Vents, nut slots and side holes | Short 45° crowns. Inspect bridges, horizontal screw clearance and the first layer at the nut seats. The two bridge pockets have 2.95 of outer wall. |
| Grilles | Full 4 front and 3.6 lid thickness. The minimum nominal web between holes is 2. Check for missing loops in the local preview. |
| I/O clips | A 3-wide relief on the outside leaves 1.2 around the window for the shield clips. Handle the plate by its solid edges. Verify on B. |
| Cage screws | Each 3 jaw has a 2-deep head pocket leaving 1 under the head. This local exception preserves engagement with the supplied short screw. The deck carries the weight. Test the seats on A. |
| Flush head seats | The narrow end of the cone on the 3 rear plate leaves 1.6 of straight bore. The 4 front, 3.6 lid and 4 bridge wall leave more. Test the strap and E. |

The front, rear and lid have 0.5 corner chamfers. Flat bearing edges stay square to preserve the seat width. Trim only loose first-layer flash. Retain a clean, flat contact surface.

The release check samples the two side walls above the vent roofs, the five deck ribs and the crosspiece in OrcaSlicer toolpaths. It requires continuous wall lines over at least 2 per side at every sampled layer. It does not measure every sliver around recesses or predict adhesion, corner lift or strength. Inspect the actual Creality Print preview and cold samples as described in [the print card](printing.md).
