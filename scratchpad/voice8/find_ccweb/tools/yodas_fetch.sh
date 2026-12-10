#!/bin/bash
# Stream one YODAS2 audio shard and extract the named videos (no full shard on disk).
# Usage: yodas_fetch.sh <sub> <shard_int> <outdir> <id1> [id2 ...]
set -euo pipefail
SUB=$1; SH=$(printf '%08d' "$2"); OUT=$3; shift 3
mkdir -p "$OUT"
URL="https://huggingface.co/datasets/espnet/yodas2/resolve/main/data/$SUB/audio/$SH.tar.gz"
MEM=(); for id in "$@"; do MEM+=("./$id.wav"); done
TMP="$OUT/tmp_${SUB}_$SH"; mkdir -p "$TMP"
curl -sL --retry 3 --max-time 900 "$URL" | tar xzf - -C "$TMP" --occurrence=1 "${MEM[@]}" 2>"$TMP/tar.err" || true
for id in "$@"; do
  f="$TMP/$id.wav"
  if [ -s "$f" ]; then
    sha=$(sha256sum "$f" | cut -d' ' -f1)
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
    ffmpeg -v error -y -i "$f" -c:a flac "$OUT/$id.flac"
    fsha=$(sha256sum "$OUT/$id.flac" | cut -d' ' -f1)
    echo "{\"audio_id\": \"$id\", \"sub\": \"$SUB\", \"shard\": \"$SH\", \"shard_url\": \"$URL\", \"member\": \"./$id.wav\", \"wav_sha256\": \"$sha\", \"duration_s\": $dur, \"flac\": \"$OUT/$id.flac\", \"flac_sha256\": \"$fsha\", \"retrieved\": \"$(date -u +%Y-%m-%d)\"}" >> "$OUT/fetch_log.jsonl"
    rm -f "$f"
  else
    echo "{\"audio_id\": \"$id\", \"sub\": \"$SUB\", \"shard\": \"$SH\", \"error\": \"not found\"}" >> "$OUT/fetch_log.jsonl"
  fi
done
cat "$TMP/tar.err" >> "$OUT/tar_err.log"; rm -f "$TMP/tar.err"; rmdir "$TMP"
