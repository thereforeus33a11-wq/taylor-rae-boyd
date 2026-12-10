#!/bin/sh
# canon_tools test suite: syntax checks, the JS API test, then every Python test (synthetic shapes only).
# Needs python3 with numpy, scipy, Pillow and jsonschema, and Node 22.
set -e
cd "$(dirname "$0")"
for f in *.py tests/*.py; do python3 -m py_compile "$f"; done
for f in *.mjs tests/*.mjs; do node --check "$f"; done
bash -n run_tests.sh
node --test tests/js_api.test.mjs
python3 -W ignore::ResourceWarning -m unittest discover -s tests -v "$@"
