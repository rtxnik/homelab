#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../out/x10sdv"
name=$1
file=$name.stl
# Leave detection on for verification. Any actual support, even on the pan, fails packaging.
settings=(--set enable_support=1 --set 'support_type=normal(auto)' --set bottom_shell_layers=5)
case "$name" in
    base|deck|rear|panel|lid)
        settings+=(--set brim_type=outer_only --set brim_width=10 --set brim_object_gap=0.2) ;;
    *) settings+=(--set brim_type=no_brim) ;;
esac
if [[ $name == fit-kit ]]; then
    file=fit-kit.3mf
    settings+=(--keep-position)
fi
agents-cad slice "$file" --printer 'Creality K2 Plus 0.4 nozzle' \
    --process '0.20mm Strength @Creality K2 Plus 0.4 nozzle' \
    --filament 'Hyper ABS @K2 Plus-all' --plate 'Textured PEI Plate' \
    --out "slice/$name" "${settings[@]}"
