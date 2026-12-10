#!/bin/sh
# Chatterbox 0.5B + Chatterbox-Turbo 350M + ChatterboxVC (all MIT; outputs carry the inaudible Perth watermark: keep it).
# chatterbox-tts 0.1.7 pins torch 2.6 (no Blackwell sm_120 kernels): install it without deps on torch 2.8 cu128,
# then its other pins (gradio left out), then add any module the import still misses (bounded loop).
set -e
. /workspace/taylor/voice12/inst/env12.sh
export UV_CACHE_DIR=/root/tl/uvc-cbx
PY=/root/tl/cbx-env/bin/python; C=/root/tl/torch28.txt
date
[ -d /root/tl/cbx-env ] || uv venv -q -p 3.12 /root/tl/cbx-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY --no-deps chatterbox-tts==0.1.7
uv pip install -q --python $PY -c $C 'numpy>=1.24,<2' librosa==0.11.0 s3tokenizer transformers==5.2.0 diffusers==0.29.0 \
  'resemble-perth>=1.0.0' conformer==0.3.2 safetensors==0.5.3 spacy-pkuseg pykakasi==2.3.0 pyloudnorm omegaconf soundfile huggingface_hub
for n in 1 2 3 4 5 6 7 8; do
  M=$($PY -c "
try:
    import chatterbox.tts, chatterbox.tts_turbo, chatterbox.vc; print('OK')
except ModuleNotFoundError as e:
    print(e.name)" 2>/dev/null | tail -n 1)
  [ "$M" = OK ] && break
  case "$M" in perth) P=resemble-perth ;; pkuseg) P=spacy-pkuseg ;; *) P=$(echo "$M" | cut -d. -f1) ;; esac
  echo "adding missing module $M -> $P"; uv pip install -q --python $PY -c $C "$P"
done
$PY -c "import chatterbox.tts, chatterbox.tts_turbo, chatterbox.vc, torch; print('chatterbox ok (tts, turbo, vc)', torch.__version__, torch.cuda.get_arch_list())"
$PY -c "from huggingface_hub import snapshot_download as s; print(s('ResembleAI/chatterbox')); print(s('ResembleAI/chatterbox-turbo'))"
$PY -c "import importlib.metadata as m; print({k: m.version(k) for k in ['chatterbox-tts','torch','transformers','diffusers','resemble-perth','numpy']})"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
