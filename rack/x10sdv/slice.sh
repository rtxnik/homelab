#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../out/x10sdv"
name=$1
# Leave detection on for verification. Any actual support, even on the pan, fails packaging.
settings=(--set enable_support=1 --set 'support_type=normal(auto)' --set bottom_shell_layers=5
          --set sparse_infill_pattern=gyroid
          --set initial_layer_speed=20 --set initial_layer_infill_speed=25
          --set initial_layer_acceleration=500 --set initial_layer_travel_speed=30%
          --set brim_type=outer_only --set brim_width=10 --set brim_object_gap=0
          --set elefant_foot_compensation=0)
agents-cad slice "$name.stl" --printer 'Creality K2 Plus 0.4 nozzle' \
    --process '0.20mm Strength @Creality K2 Plus 0.4 nozzle' \
    --filament 'Hyper ABS @K2 Plus-all' --plate 'Textured PEI Plate' \
    --out "slice/$name" "${settings[@]}"
