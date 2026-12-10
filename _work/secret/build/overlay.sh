#!/bin/sh
# SEC0's test copy: app/ copied to a folder outside the repo, SEC0's new files (build/app/) laid over it, and the
# test-only api_extra.py put beside the canary helpers. Prints the folder. Never writes app/.
#   sh _work/secret/build/overlay.sh            -> $TAYLOR_LIVE2/../secret_overlay/app (or /tmp/secret_overlay/app)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
BASE="${TAYLOR_LIVE2:+$(dirname "$TAYLOR_LIVE2")}"
OUT="${SECRET_OVERLAY:-${BASE:-/tmp}/secret_overlay}"
case "$OUT" in "$REPO"|"$REPO"/*) echo "overlay must be outside the repo: $OUT" >&2; exit 1;; esac
rm -rf "$OUT/app"
mkdir -p "$OUT"
cp -a "$REPO/app" "$OUT/app"
cp -a "$HERE/app/." "$OUT/app/"
cp "$HERE/api_extra.py" "$OUT/app/tests/unit/hands/lib/api_extra.py"
echo "$OUT/app"
