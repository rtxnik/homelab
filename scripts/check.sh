#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 rack/cad/check.py
python3 -m unittest discover -s rack/cad
