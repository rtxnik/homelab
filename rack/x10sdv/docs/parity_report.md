# OBJ audit

The supplied parse_obj.py and analyze.py ran against the three original meshes. The assembly OBJ lacks the lid and panel, so the individual exports define their extents. Convert original (X,Y,Z) to (X,118−Z,Y). The assembled mesh is never a CAD input.

| Reference | Measured bounds in original axes | Consequence |
|---|---|---|
| base, 64,548 vertices | ±109.5, 0…128.5, −122…118 | Reduce width and relocate posts. |
| lid, 19,236 vertices | ±109.5, 126.9…131.5, −122…118 | Remove the 1.6 projection. |
| face, 32,988 vertices | ±126, 0…132.5, 116.4…122 | Bring grille inside thickness. |
| board cylinders | X ±78.74, depths −106.84, −81.50, 48.10 | F is 2.48 out. Use the board table, including the 0.09 X correction. |

This is an input audit. The physical IO datum, actual bracket, cable bend radii and insertion path still require a trial. It does not certify equivalence of all accessory details.
