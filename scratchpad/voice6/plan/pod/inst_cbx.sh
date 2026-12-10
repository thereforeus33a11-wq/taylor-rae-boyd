#!/bin/sh
# Chatterbox 0.5B + Chatterbox-Turbo (MIT; outputs carry the inaudible Perth watermark, leave it in).
# chatterbox-tts 0.1.7 pins torch 2.6 (no Blackwell sm_120 kernels): install it without deps on torch 2.8 cu128,
# then its other pins, then add any module the import still misses (bounded loop).
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvc-cbx UV_LINK_MODE=copy
PY=/root/tl/cbx-env/bin/python; C=/root/tl/torch28.txt
date
[ -d /root/tl/cbx-env ] || uv venv -q -p 3.12 /root/tl/cbx-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY --no-deps chatterbox-tts==0.1.7
uv pip install -q --python $PY -c $C librosa==0.11.0 s3tokenizer transformers==5.2.0 diffusers==0.29.0 resemble-perth \
  conformer==0.3.2 safetensors==0.5.3 pyloudnorm omegaconf soundfile numpy huggingface_hub
for n in 1 2 3 4 5 6 7 8; do
  M=$($PY -c "
try:
    import chatterbox.tts; print('OK')
except ModuleNotFoundError as e:
    print(e.name)" 2>/dev/null | tail -n 1)
  [ "$M" = OK ] && break
  case "$M" in perth) P=resemble-perth ;; pkuseg) P=spacy-pkuseg ;; *) P=$(echo "$M" | cut -d. -f1) ;; esac
  echo "adding missing module $M -> $P"; uv pip install -q --python $PY -c $C "$P"
done
$PY -c "import chatterbox.tts as t, torch; print('chatterbox ok', torch.__version__)"
$PY -c "import chatterbox.tts_turbo; print('turbo module ok')" || echo 'TURBO MODULE MISSING: arm C2 skipped'
$PY -c "from huggingface_hub import snapshot_download as s; print(s('ResembleAI/chatterbox')); print(s('ResembleAI/chatterbox-turbo'))"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
