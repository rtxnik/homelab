#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Only expose pytest's isolated environment to this one interpreter.
PYTHONPATH=$(../out/tests/bin/python -c 'import sysconfig;print(sysconfig.get_path("purelib"))') \
    agents-cad python -m pytest -q -p no:cacheprovider tests
