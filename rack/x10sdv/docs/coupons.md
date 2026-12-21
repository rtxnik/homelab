# Fit record

**Run this before printing the enclosure.** The 2026-12-15 Hyper ABS measurements set the starting clearances. On 2026-12-18 the owner reported that small parts detached during the grouped print. The time and cause of the first detachment are unknown. Record actual values in millimetres on page 5 of `rear-template.pdf` or below.

Date ____   Printer ____   Creality Print version ____   Hyper ABS spool ____   Drying ____
Process ____   Nozzle / bed / chamber ____   Plate ____   CFS ____   Actual layer height ____

## 1. Check the paper templates

Use A4 landscape at 100% / actual size. Disable fit-to-page. Measure both 100 mm scales on each page. If either differs, correct the print settings before comparing parts. Use calipers for final dimensions.

| Page | Method | Record |
|---|---|---|
| 1. Rear | Viewed from behind, PCB X = 0 is on the right. Cut the inner outline. Align the board and original shield. The trial window spans X 13.87 to 172.62 from board zero. Allow at least 1 at each end of the port field. Check fan pitch, guards, power exit and card tab. | Port edges ____ / ____  Shield ____ |
| 2. Front | Centre the face in U2–U4. Check every slot, rail pitch, tray removal and room for the switch. Confirm at least 212 clear width for the planned 2 per side and a flat U1 support with top 0.425 above the bottom of U2. | Opening ____  Pitch ____  Support ____ |
| 3. Board | Match all four holes. Check the PCIe slot centre and rear edge from the actual PCB. Inspect the underside for components near each Ø10 seat. | Board SKU ____  Slot X ____ |
| 4. Cage and card | Align cage body bottom and front. Compare both rows at both longitudinal stations. Compare the flange from above, the tongue and the side notch. | Cage ____  Card SKU ____  Flange ____ |

## 2. Check adhesion and fit

Record which trial you printed. The separate Grip 02 jobs let you check adhesion before committing the other parts. The optional Ramp12 project prints 00–06 together. In that job inspect all seven brims during printing and check every cooled sample before fitting hardware.

For separate jobs, follow the [print card](printing.md) for `first-layer`. Watch both layers. If it stays flat, try the full-height `bridge` alone. Continue with `strap`, `insert`, `jaw`, `gauge` and `shield` in separate jobs. Keep all labels up. Let each part cool, trim its brim and check for first-layer flare before measuring. Reject cracks, bowed surfaces or missing walls. Check the [hardware list](BOM.md).

| Trial | Record before continuing |
|---|---|
| `first-layer` | Lines joined ____  Brim attached ____  Corners flat ____  Slot open ____ |
| `bridge` | Flat after cooling ____  First-layer flare ____  Nut pockets clear ____ |
| Lower edges | Job ____  Rough band height (mm) ____  Underside gaps or ridges ____  Corner lift ____ |
| Any failure | Part ____  Layer or elapsed time ____  First lifted edge ____  Nozzle contact ____  Photo of underside ____ |

| Mark | Measurement and acceptance | Actual |
|---|---|---|
| A | Measure between the cheeks at both ends and heights. Accept 146.4–146.6. Press gently at each root. Reject splitting or permanent movement. | ____ |
| A2 | Measure end to end, nominal 146. Slide into A by hand. Sight both pairs of holes at 10 and 21.8 above the seat. The blind marks are unthreaded. Keep screws out of A2. | ____ |
| A + cage | Replace A2 with the metal cage. Match a pair of threaded holes, then repeat at the other station. Centre the cage and fit the two shims as described below. Start the supplied M3 × 2.5 from both sides. Confirm the Ø6.6 recess takes the head, the 1 land holds, the head seats and threads neither bottom nor strip. | ____ |
| B | Fit the whole real I/O shield in the 158.75 × 44.45 opening. All clips must latch on the 1.2 band without cracking or rocking. Test plug insertion. Measure the printed band, allowed 0.94–1.32. | ____ |
| B + card | Slide B over the outward flange. Check the real notch, seated height, blade, 10.2 trial tongue width, 3.2 pocket depth when the base is available and the M3 × 12 clamp. Verify the card can sit fully in the socket with the shield aligned. | ____ |
| C1 / C2 / C3 | Measure the insert knurl OD and length before heating. The trial is 4.6 × 5.7. Measure cold printed bores with gauge pins or smooth shanks. CAD diameters 4.6 / 4.8 / 5.0, depth 7.2. Start with **C2**. | OD ____ L ____  Bores ____ / ____ / ____ |
| C | Follow the insert supplier's bore and heating instructions. Press squarely and flush, cool fully, then use the strap's 3.6 station marked C and M3 × 8. Put the long end over the left edge for C1/C2. For C3 turn the long end towards the C labels and away from the E wall. Check free threads, clean face, flush head and no spinning, bulging or splitting after repeated removal. | Chosen ____  Depth ____  Cycles ____ |
| D | Slide a DIN 934 M3 nut in from the inner side with flats horizontal. Hold the strap against the column, countersink facing out. Try 4 and 3 separately with M3 × 12. No forced entry, nut rotation, proud head or bottoming. | ____ |
| E + bridge | Align the solid end of the bridge against the outside of E with nut pockets up. Drop in two nuts, corners down. Drive both M3 × 16 from above the C pad through E. The heads should sit flush and the joint should not rock. Remove the bridge and save it. | ____ |
| Strap | Check the switch barrel, LED and fan hardware in the three plain holes. The switch test checks diameter only. Confirm enough thread for the 4-thick front panel. | ____ |

**Only C2 matches the current chassis pilot.** If C1 or C3 works better, stop and correct the insert dimensions or the calibrated `IF-PRESS` value in `config.toml`. Recheck the remaining boss wall and bottom thickness and regenerate the kit before printing the case. The three bores track the chosen centre and its ±0.2 alternatives. After a change update the dimensions on this sheet and check the new C2. Do not add the vertical screw allowance to the insert rule.

### Centre the metal cage before tightening

Use the same procedure on A and the full deck. The drawing allows ±0.10 on cage width. At a 146.6 jaw opening and 145.9 cage width, pushing the cage against one side leaves 0.70 on the other. A 2.5 screw through a 1.0 land then reaches only 0.80 into the cage on that side.

1. With the cage resting on the deck, measure both side gaps at each station with feeler gauges. Centre it so the two gaps differ by at most 0.10. Check the upper and lower holes. Stop if the jaws are bowed.
2. Use four flat, deburred metal shims, each as thick as its measured gap without forcing a fit. Aim for a snug sliding fit with no rocking. The nominal shim is 0.25 thick. Use page 4 for the 12 × 24 pattern. Both holes are on the centre line, 6 and 17.8 from the lower edge. Check both on the real cage before assembly. Prepare and clean the shims away from the electronics. Remove all swarf. The shims are retained by both screws. Do not leave loose metal in the chassis.
3. Check actual screw reach as under-head length less measured land and shim. With the centred trial dimensions the nominal reach spans 1.10–1.40. Chamfers, thread runout and actual head seating can reduce useful engagement. Check both sides on A. Each screw should turn freely into the thread by hand and seat firmly without touching bottom. Reject binding, loose heads, jaw flex, cracked seats or a rocking cage. Do not substitute longer screws without establishing the safe depth.
4. Repeat with all four shims on the deck. Check again with the lid on and drives fitted. Record any change after a warm cycle.

| Station | Left gap / shim | Right gap / shim | Actual engagement and clamp result |
|---|---|---|---|
| 52.35 from front | ____ / ____ | ____ / ____ | ____ |
| 131.55 from front | ____ / ____ | ____ / ____ | ____ |

## 3. Check the parts under load

Print and fit the rear and deck first. Stop if a real port, latch, wire, screw or bracket disagrees with the trial. Check the entire deck opening at several points before installing drives.

| Check | Cold | Warm, elapsed time ____ | After cooling |
|---|---|---|---|
| Pan sits flat and all four deck supports bear | ____ | ____ | ____ |
| Lid to cage, target at least 1.5 | ____ | ____ | ____ |
| Card and cable clearance, target at least 1.5 away from supports | ____ | ____ | ____ |
| Deck drop at a repeatable marked point, investigate movement above 0.30 | ____ | ____ | ____ |
| Joint movement, insert lift, cracks or rattles | ____ | ____ | ____ |
| Drive, HBA and CPU temperatures within their own specified limits | ____ | ____ | ____ |

Log mass, fan direction, ambient temperature and drive count. Stop loading if the gaps close, a joint slips, deflection grows or temperatures exceed equipment limits. A short trial cannot establish long-term creep resistance.
