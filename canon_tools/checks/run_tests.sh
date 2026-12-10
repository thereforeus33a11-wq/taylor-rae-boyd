#!/bin/sh
# W0b checks: run every test (synthetic shapes only; no images of anyone, no keys).
#   sh canon_tools/checks/run_tests.sh
# Needs python3 with numpy, scipy and Pillow (installed here if missing).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 -c "import numpy, scipy, PIL" 2>/dev/null || python3 -m pip install -q numpy scipy pillow
for f in "$HERE"/*.py "$HERE"/tests/*.py; do python3 -m py_compile "$f"; done
bash -n "$0"
cd "$HERE/tests"
python3 -m unittest test_pose test_render test_sweep test_poke test_combos test_readiness
