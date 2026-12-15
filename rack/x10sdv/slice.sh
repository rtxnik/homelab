#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../out/x10sdv"
name=$1
settings=()
if [[ "$name" == base ]]; then
    settings+=(--set enable_support=1 --set support_type=normal\(auto\))
fi
agents-cad slice "$name.stl" --printer 'Creality K2 Plus 0.4 nozzle' \
    --process '0.20mm Strength @Creality K2 Plus 0.4 nozzle' \
    --filament 'Hyper ABS @K2 Plus-all' --plate 'Textured PEI Plate' \
    --out "slice/$name" "${settings[@]}"
