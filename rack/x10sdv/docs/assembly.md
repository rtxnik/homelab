# Bench assembly and load checks

![Six printed parts and the card bay](../assembly.png)

Use [the parts list](BOM.md) and complete [the fit record](coupons.md) first. Keep the unit outside the rack and disconnected while fitting the hardware. X increases to the right when facing the front. The HBA is on the left. All dimensions below are in millimetres.

## Assembly order

1. **Check the empty pan.** Put the cooled base on a flat surface. Check for lift, cracks and blocked holes. Lower the bare deck onto its three low supports. Lay the bridge across the fourth support and the raised pad on the deck. All four corners must bear without tightening anything. Fit the front, rear and lid dry. Stop on rocking, bow or misaligned holes. Remove the panels and deck.
2. **Set 13 inserts vertically.** Fit four at the board seats, three at the deck seats and six at the top of the walls. Use the setting proven on C2. Check the cold tool first. The three deck seats allow an Ø11 straight barrel along the 47 of wall above them. Support the base and press the inserts square and flush. Wait for full cooling and check every thread. The end columns and bridge take nuts.
3. **Test the end joints.** Feed the eight M3 nuts from inside the pan, with flats horizontal. Use the front and rear M3 × 12 screws to verify alignment. Remove the screws and temporarily retain the nuts while handling the chassis. Never leave loose metal near electronics. Keep track of any temporary retainers.
4. **Lower the mainboard straight down.** The rear and deck are still off. Align C/F/H/J and check the Ø10 contact areas before tightening the four screws evenly by hand. Check underside clearances, connectors, the cooler, DIMMs and the grounding scheme. Attach cables that will become inaccessible under the drive bay.
5. **Seat the HBA.** Guide the lower tongue into the open pocket at the rear. Watch the offset flange as it passes the left rear column. Check full engagement in the socket without using a clamp screw to pull it down. Check actual plug direction and bend clearance. The trial reserves 13 × 40 × 35 for plug bodies projecting forward from the card. A cable bend needs more space.
6. **Close the rear.** Fit the shield from inside and test all spring fingers. Install the two exhaust fans, guards and cable trim. Pass the harness before closing the plate. Move the back straight in from behind, guiding the shield over the ports and the slot over the outward flange. Secure with four M3 × 12 flat heads. Clamp the card with the separate M3 × 12 cap screw, Ø7 washer above the flange and Ø6 washer with nut below the ledge. Hold a nut flat toward the rear panel. Confirm the panel closes the tongue pocket, the board remains flat and no port is obstructed.
7. **Prepare the deck outside the case.** Drop two nuts into the bridge from above, one corner down. Put the bridge's slotted end on the raised left pad behind the shorter jaw. Its two side holes must face the left wall. Run the M3 × 35 cap screw down through the slot and pad. Use Ø7 washers on both sides and a nut below. Leave slight lateral movement for alignment. The long slot allows the crosspiece to move towards the wall.
8. **Lower the deck and bridge together.** Keep cables clear. The crosspiece sits *above* the HBA. Start three M3 × 8 cap screws with Ø6 washers and both side M3 × 16 flat heads. Confirm full bearing and both flush side heads before seating the screws by hand. Reach the through nut from behind the deck with a slim 5.5 open-ended wrench. The checked access envelope is 10 wide and 2.8 thick. Hold the nut while finishing the top screw. Check the underside for clearance and remove all temporary retainers.
9. **Fit the empty cage.** Feed it through the open front, flat on the deck. Match the body front to Y = 0. Centre the cage at both stations. Slide the four measured shims down from above, one per vertical pair of holes. Start the eight supplied screws through the Ø8 side ports with a straight, slim driver. Engage both screws through each shim before seating any head. Alternate sides without squeezing the jaws. Account for all four shims during assembly and removal. Verify tray release and closing before connecting power and data. The rear plug block in CAD allows 42 of straight space. Check actual wire bends and keep them clear of the fans and sharp edges.
10. **Close the front and top.** Fit the controls on the left and route their leads. Fasten the front with four M3 × 12 flat heads. Check the bezel and all tray latches. Fit the lid with six M3 × 8 flat heads. No screw should stand proud. Count hardware, remove loose pieces and check that nothing rattles.
11. **Support before loading.** Place the empty enclosure on an independently rated metal shelf in U1. Centre the face in U2–U4. Fit the rack screws and washers only after the whole floor bears on the shelf. Add drives in stages. Support the floor when removing the chassis. Never lift by the ears, lid, bridge or bezel.

Use the equipment makers' limits and a manual driver. Stop if a head digs in, an insert moves, a nut turns in plastic, a layer separates or the PCB flexes. The case screws are service fasteners. Avoid repeated heavy tightening.

## Clearance checks

Distances measured between the exported solids, in millimetres. These dimensions use the trial card and bare PCB. Measure the actual components including solder and cable ends.

| Interface | Nominal | What to inspect |
|---|---:|---|
| PCB underside to tongue support | 1.55 | Inspect solder and fasteners at the left rear corner. The tab has 2.14 of vertical capture. |
| Card to side bearings / deck / bridge | 1.665 / 1.875 / 3.00 | Confirm full insertion, cooler and connector clearance. |
| Cage to bridge | 2.057 | The rounded corner retains 1.71 with a 0.35 side shift and 0.10 extra cage depth. |
| Cage to lid | 2.10 | Keep at least 1.5 after closing and warming. |
| Bezel to front | 0.793 minimum at corners | Check tray access, including its release lever. |
| Rear plug block to lid | 3.80 | Check lead bend and extraction separately. |

## What the calculations cover

The following screening cases use the warm continuous-service assumptions in `config.toml`. The limits are design choices of 2.5 MPa along the layers and 1 MPa across them above 35 °C. The illustrative effective modulus is 500 MPa. These are not certified Hyper ABS properties. The fully supported enclosure mass of 4 kg and loaded cage mass of 1.7 kg are assumptions. Weigh the actual system and use the shelf manufacturer's rating.

- A 4 kg enclosure suspended 120 from the rails would put 4.71 N·m on the face continuously. The shelf carries the chassis. Its STEP solid only shows the expected bearing plane.
- The cage rests on two strips on the flat deck. Five upright ribs feed the three low supports. A separate beam takes the remaining corner above the card. The side screws restrain the cage. The 1 mm lands under their heads do not carry its static weight.
- Screen each short member separately as a cantilever with the full 16.677 N gravity load. Take only two continuous 2 mm skins as width b = 4, ignoring the infill. The long axis runs along the printed layers. For span L and section height h use bending 6FL/(bh²), peak shear 1.5F/(bh) and tip movement 4FL³/(Ebh³).

| Section | L | h | Bending, MPa | Shear, MPa | Tip, mm |
|---|---:|---:|---:|---:|---:|
| Deck rib | 45 | 24 | 1.954 | 0.261 | 0.220 |
| Card bridge | 34 | 20 | 2.126 | 0.313 | 0.164 |

The two side bolts take the overturning reaction at the bridge. The long vertical bolt holds the deck to it. The uniform-section estimate does not capture stress concentrations at holes, fillets or nut slots, clamp preload, local bearing, insert pull-out, wall flexibility, shock, layer defects or long-term creep.

The lid has 2.1 nominal air above the cage body. A simply supported 1-wide solid strip, 198 span and 3.6 thick, gives 0.39 mm of self-weight sag at 1.08 g/cm³ and 500 MPa using 5qL⁴/(384EI). Real perforations, edge restraint, warping and temperature change the result. Check at least 1.5 clearance on the warm assembly and keep loads off the lid.

## Commissioning

Check cold and warm clearances, all fans, plug retention, the cable exit and temperatures under supervised drive and CPU activity. Repeat at the same marked points after cooling and after extended use. Record mass, time and movement on the [fit record](coupons.md). Stop on growing movement, a loose joint, fan contact or excessive temperature. Resolve any loss of support before unattended use.
