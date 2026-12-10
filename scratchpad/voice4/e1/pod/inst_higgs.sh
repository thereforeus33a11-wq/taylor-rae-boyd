#!/bin/sh
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
U=/usr/local/bin/uv; PY=/root/tl/higgs-env/bin/python
date; cd /root/tl/higgs-audio && git log -1 --format='%H %cd'
[ -d /root/tl/higgs-env ] || $U venv -q -p 3.10 /root/tl/higgs-env
printf 'torch==2.8.0\ntorchaudio==2.8.0\ntorchvision==0.23.0\n' > /root/tl/higgs-constraints.txt
$U pip install -q --python $PY --torch-backend cu128 -c /root/tl/higgs-constraints.txt torch torchaudio torchvision
$U pip install -q --python $PY --torch-backend cu128 -c /root/tl/higgs-constraints.txt -r /root/tl/higgs-audio/requirements.txt -e /root/tl/higgs-audio soundfile
$PY -c "import torch, transformers, boson_multimodal; print('torch', torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0), 'tf', transformers.__version__)"
$PY -c "from huggingface_hub import snapshot_download as s; print(s('bosonai/higgs-audio-v2-generation-3B-base')); print(s('bosonai/higgs-audio-v2-tokenizer'))"
date; echo INSTALL-DONE
