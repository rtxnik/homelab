# Inputs and decisions for the first fit

The supplied archive is homelab-rack-main at b30cb1b. Keep it read-only outside the published source. Its PCB manual MNL-1726 PDF page 34 (2-7) shows memory population, not port extents. The quick reference shows connector order. The ICY DOCK drawing dated 2023-08-28 shows 146 × 140.6 × 41.3 mm, the 52.35 + 79.20 and 10 + 11.8 chains and M3 × 2.5 screws. It does not establish safe thread depth. The rear and the two columns of four trays are distinct. Do not measure port centres off the illustration.

- [Mini-ITX addendum](https://content.instructables.com/ORIG/FJD/TETT/GU59XBKK/FJDTETTGU59XBKK.pdf) and [microATX interface](https://doc.xdevs.com/doc/_PC_HW/Form_factors/matxspe1.2.pdf) inform the board and shield datums in the [rack brief](https://github.com/rtxnik/homelab/pull/3). The board has C/F/H/J. Do not infer B from a drawing without a datum.
- [EIA rack spacing diagram](https://public.dhe.ibm.com/systems/support/system_x_pdf/46w6897.pdf#page=143) and [DP-0048](https://wiki.deskpi.com/rackmate/rackmate-t2/) support a repeating three-hole pattern and 212 mm opening. Keep horizontal pitch configurable and check it on the rack.
- [Small rack shelf examples](https://www.printables.com/tag/serverrack) suggest a separate support under a removable enclosure. The supplied archive contains no honeyitx or woodnas checkout. No external project files were copied.
- [CNC Kitchen M3 × 5.7](https://cnckitchen.store/collections/threaded-inserts) is a candidate only. Measure knurl OD and length before using the fit rules. No supplier pull-out rating or installation temperature is assumed. The 2026-12-15 coupon governs Hyper ABS fit.

## Decision log

| ADR | Constraint and options | Decision and consequence |
|---|---|---|
| 001 | Mesh editing loses dimensions. Python or GUI CAD | build123d in agents-cad for scripted STEP and independent measurements. OBJ is audit input only. |
| 002 | 219 exceeds 212. T0 lacks depth | T2 only for first fit. Centre a 208 body, leaving 2 per side. Move posts inboard and shift the cable opening left. Verify the 260 depth with connectors. |
| 003 | No board B datum. Guess or measure | **Open**. Keep X = −73.78 provisional. Print the rear template at actual size. Record the leftmost and rightmost ports from the PCB left edge and require 1 mm margin on each side. Check the shield clips. |
| 004 | Decorative rear screws imply false fixings | Omit all four. The rear is integral to the base. |
| 005 | 252 face, 240 base. Split or one piece | One piece on K2 Plus. Allow margin for a brim. No small-bed variant. |
| 006 | 4 kg at 120 mm would put 4.71 N m on the ears continuously | Require a rated metal shelf with full contact under the floor. The ears locate only. Verify shelf bearing height and airflow before loading. |
| 007 | 12 or 16 button, wire or printed fan protection | Trial 12 mm switch and external wire guards. Confirm barrel, nut and LED holder sizes before printing. |
| 008 | Public distribution requires rights and physical checks | Follow the repository MIT license for new code. No redistribution of reference files, tag or public release until review and physical checks. |
| 009 | 3 mm walls and a 10 mm post cannot stay at X = 103 inside 208 | Use 10 mm posts at ±99. Make lid perforations flush. Keep the external ear datums and PCB targets. A 0.2 layer rounds 9.35 to 9.4, check the shield physically. |
| 010 | Screw length and wall thickness compete | Keep M3 × 2.5 and a 1 mm counterbore. A centred cage leaves 0.25 gap per side, giving 1.25 mm nominal engagement before clamping. Check the jaw coupon before torque. Never substitute longer screws on an unmeasured cage. |
