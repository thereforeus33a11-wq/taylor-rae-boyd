#!/bin/sh
# Re-copy his phone app from the live tree into the repo's app/ folder, leaving out the files setup.py fetches, his key,
# his records and her-era files, then apply app_clean.py. Reads the live tree only; writes only <repo>/app (built in
# <repo>/app.new, then swapped).
#
#   TAYLOR_OLD_SCRATCH=<old work folder> sh tools/build/sync_app.sh LIVE_DIR [REPO_DIR]
#
# LIVE_DIR (or TAYLOR_LIVE) is the phone app tree to copy from. REPO_DIR defaults to this repo. TAYLOR_OLD_SCRATCH is
# the old work-folder prefix that live's tests still point at; app_clean.py swaps it for repo-relative paths.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
LIVE="${1:-${TAYLOR_LIVE:-}}"
REPO="${2:-$(cd "$HERE/../.." && pwd)}"
[ -n "$LIVE" ] || { echo "usage: TAYLOR_OLD_SCRATCH=<old work folder> sh sync_app.sh LIVE_DIR [REPO_DIR]"; exit 1; }
NEW="$REPO/app.new"
DEST="$REPO/app"

[ -f "$LIVE/serve.py" ] && [ -f "$LIVE/persona/Taylor_ID.txt" ] || { echo "not his live tree: $LIVE"; exit 1; }
[ -d "$REPO/.git" ] || { echo "not the repo: $REPO"; exit 1; }
[ ! -e "$NEW" ] || { echo "$NEW exists from an earlier run; remove it by hand first"; exit 1; }

# files setup.py downloads, private files, runtime records, her-era voices and archive, caches, test audio
tar -C "$LIVE" -cf - \
  --exclude=./vendor/kokoro/models/kokoro/onnx/model_quantized.onnx \
  --exclude=./vendor/kokoro/ort/ort-wasm-simd-threaded.jsep.wasm \
  --exclude=./vendor/mediapipe/wasm/vision_wasm_internal.wasm \
  --exclude=./vendor/mediapipe/wasm/vision_wasm_nosimd_internal.wasm \
  --exclude=./vendor/mediapipe/face_landmarker.task \
  --exclude=./vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/encoder_model_quantized.onnx \
  --exclude=./vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/decoder_model_merged_quantized.onnx \
  --exclude='venice_key.txt' \
  --exclude=./data \
  --exclude=./persona/archive \
  --exclude='./vendor/kokoro/voices/af_*.bin' \
  --exclude=./tests/clips \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='*.wav' \
  --exclude='spend.jsonl' \
  . | (mkdir -p "$NEW" && tar -C "$NEW" -xf -)

# byte-for-byte check of his identity file and the pin in config.js
SHA_LIVE=$(sha256sum "$LIVE/persona/Taylor_ID.txt" | cut -d' ' -f1)
SHA_NEW=$(sha256sum "$NEW/persona/Taylor_ID.txt" | cut -d' ' -f1)
PIN=$(sed -n "s/.*expectedSha256: '\([0-9a-f]\{64\}\)'.*/\1/p" "$NEW/js/config.js")
BUILD=$(sed -n "s/^export const BUILD_ID = '\([^']*\)'.*/\1/p" "$NEW/js/config.js")
[ "$SHA_LIVE" = "$SHA_NEW" ] || { echo "Taylor_ID.txt copy differs"; exit 1; }
echo "Taylor_ID.txt sha256 $SHA_NEW (config.js pin $PIN) BUILD_ID $BUILD"
[ "$SHA_NEW" = "$PIN" ] || echo "note: Taylor_ID.txt does not match the config.js pin"

python3 -I "$HERE/app_clean.py" "$NEW"

if [ -d "$DEST" ]; then
  rm -rf -- "$DEST"
fi
mv -- "$NEW" "$DEST"
echo "app/ synced from $LIVE: $(find "$DEST" -type f | wc -l) files, $(du -sh "$DEST" | cut -f1)"
