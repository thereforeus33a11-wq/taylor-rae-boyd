#!/bin/sh
# RESERVE ONLY (run if two or more primary installs fail). Higgs Audio v2 through native transformers 5.20.2
# (the E1 recipe). Licence: Boson Higgs Audio 2 Community Licence (conditional; see PLAN.md).
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvc-higgs UV_LINK_MODE=copy
PY=/root/tl/higgs-env/bin/python
date
[ -d /root/tl/higgs-env ] || uv venv -q -p 3.10 /root/tl/higgs-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY -c /root/tl/torch28.txt transformers==5.20.2 accelerate soundfile librosa numpy huggingface_hub
$PY -c "from transformers import HiggsAudioV2ForConditionalGeneration; import torch; print('higgs ok', torch.__version__)"
$PY -c "from huggingface_hub import snapshot_download as s; print(s('bosonai/higgs-audio-v2-generation-3B-base')); print(s('bosonai/higgs-audio-v2-tokenizer'))"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
