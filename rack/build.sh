#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
agents-cad python cad/model.py
for name in rail beam foot handle deck side t2; do
    agents-cad verify "out/$name.toml" | tee "out/$name.log"
done
make -C x10sdv -j3 verify
agents-cad python cad/preview.py
