# OBJ audit

The supplied parse_obj.py and analyze.py ran against the three original meshes. The assembly OBJ lacks the lid and panel, so the individual exports define their extents. Convert original (X,Y,Z) to (X,118−Z,Y). The assembled mesh is never a CAD input.

| Reference | Measured bounds in original axes | Consequence |
|---|---|---|
| base, 64,548 vertices | ±109.5, 0…128.5, −122…118 | Reduce width and relocate posts. |
| lid, 19,236 vertices | ±109.5, 126.9…131.5, −122…118 | Remove the 1.6 projection. |
| face, 32,988 vertices | ±126, 0…132.5, 116.4…122 | Bring grille inside thickness. |
| board cylinders | X ±78.74, depths −106.84, −81.50, 48.10 | F is 2.48 out. Use the board table, including the 0.09 X correction. |

This is an input audit. The physical IO datum, actual bracket, cable bend radii and insertion path still require a trial. It does not certify equivalence of all accessory details.

## Changed geometry

The 208 body fits between the nominal T2 rails with 2 on each side. Preserve the C/F/H/J datums and all eight rack slots. Use ±99 for the six lid axes and ±98.5 for the end screws. The front and rear fasteners now run through full-height corner columns into steel nuts.

The open pan has a continuous 4 floor and sides. It accepts the board from above with the rear removed. The deck comes out with its high bridge. The original right shelf and driver hole above J are redundant. All four board screws are accessible before fitting the deck.

Move the cage centre from X −16 to +12 and its bottom from Z 85.5 to 85.0. Keep both pairs of drawing stations and the 146.5 jaw gap. Shift all eight service ports by the same 0.5. The controls move to the left. The 149.5 × 44.5 opening leaves 1 per side around the assumed bezel before corner radii. The rounded cable opening moves to X 68–88, Z 63–109. Fit trim and strain relief separately.

The rear now carries the full shield opening and low-profile flange. For the trial horizontal datum and the offset ledge see [the drawing notes](research.md). The new grilles are full thickness with 2 or more between holes. The original cable clip rings, dummy screws and cosmetic grommet are omitted.

The tests probe the exported STEP for seating planes, fasteners, all eight driver paths, clip and tab interfaces, cooling clearances and assembly access. They weld each STL on a 0.0001 mm grid before counting connected volumes. The release check measures selected wall paths in actual slices. Physical port fit, screw engagement, cable routing, load endurance and dimensional change after cooling remain open.
