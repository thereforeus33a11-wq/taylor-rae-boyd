#!/bin/bash
# model_call.sh: the one image-edit call the recipe uses (2K output; about 0.05 USD per call, logged in
# venice_help/turnaround/spend.jsonl). Auth is added by the proxy: never look for or pass a key.
# usage: bash model_call.sh PROMPT.txt IN.png OUT.png "note"
# OUT must be under piercing_detail/ (the protected-path guard refuses anything else).
set -euo pipefail
TOOLS="$(cd "$(dirname "$0")" && pwd)"
VH="$(cd "$TOOLS/../.." && pwd)"
[ $# -eq 4 ] || { echo "usage: bash model_call.sh PROMPT.txt IN.png OUT.png note"; exit 2; }
P="$(realpath -m "$1")"; IN="$(realpath -m "$2")"; OUT="$(realpath -m "$3")"
case "$OUT" in "$VH/piercing_detail/"*) ;; *) echo "REFUSED: $OUT is not under piercing_detail/"; exit 1;; esac
python3 -c "import sys; sys.path.insert(0, sys.argv[1]); from pd_common import safe_out; safe_out(sys.argv[2])" "$TOOLS" "$OUT"
python3 "$VH/turnaround/tools/vimg.py" edit --model seedream-v5-5-edit --prompt-file "$P" --image "$IN" --out "$OUT" \
  --extra '{"resolution":"2K"}' --note "$4"
