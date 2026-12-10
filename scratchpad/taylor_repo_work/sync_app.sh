#!/bin/sh
# Re-copy his phone app from the live tree into the repo's app/ folder, with the manifest's include/exclude rules,
# then apply app_clean.py. Reads the live tree only; writes only <repo>/app (built in <repo>/app.new, then swapped).
#
#   sh sync_app.sh [LIVE_DIR] [REPO_DIR]
set -eu
LIVE="${1:-/home/user/kyoko-agent/taylor/live}"
REPO="${2:-/home/user/taylor-rae-boyd}"
HERE="$(cd "$(dirname "$0")" && pwd)"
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
