#!/bin/bash
# model_call.sh: the one image-edit call the recipe uses (2K output; about 0.05 USD per call, logged in the vimg.py spend
# ledger). In cloud sessions the network proxy adds the Venice key.
# usage: bash model_call.sh PROMPT.txt IN.png OUT.png "note"
# OUT must be under the piercing work folder (TAYLOR_PIERCING_WORK, default <TAYLOR_REFS>/piercing_detail).
set -euo pipefail
TOOLS="$(cd "$(dirname "$0")" && pwd)"
VIMG="$(cd "$TOOLS/../../venice" && pwd)/vimg.py"
[ $# -eq 4 ] || { echo "usage: bash model_call.sh PROMPT.txt IN.png OUT.png note"; exit 2; }
P="$(realpath -m "$1")"; IN="$(realpath -m "$2")"; OUT="$(realpath -m "$3")"
PDW="$(realpath -m "$(python3 -c "import sys; sys.path.insert(0, sys.argv[1]); from pd_common import PD; print(PD)" "$TOOLS")")"
case "$OUT" in "$PDW/"*) ;; *) echo "REFUSED: $OUT is not under $PDW/"; exit 1;; esac
python3 -c "import sys; sys.path.insert(0, sys.argv[1]); from pd_common import safe_out; safe_out(sys.argv[2])" "$TOOLS" "$OUT"
python3 "$VIMG" edit --model seedream-v5-5-edit --prompt-file "$P" --image "$IN" --out "$OUT" \
  --extra '{"resolution":"2K"}' --note "$4"
