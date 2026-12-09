#!/bin/sh
# VoxCPM2 (Apache-2.0), voxcpm 2.0.3 on torch 2.8 cu128. torchcodec pinned to the torch 2.8 build.
set -e
. /workspace/taylor/voice12/inst/env12.sh
export UV_CACHE_DIR=/root/tl/uvc-vox
PY=/root/tl/vox-env/bin/python
date
[ -d /root/tl/vox-env ] || uv venv -q -p 3.12 /root/tl/vox-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY -c /root/tl/torch28.txt voxcpm==2.0.3 'torchcodec==0.7.*' soundfile huggingface_hub
$PY -c "import torch, voxcpm; print('torch', torch.__version__, torch.cuda.is_available(), torch.cuda.get_arch_list())"
$PY -c "from huggingface_hub import snapshot_download as s; print(s('openbmb/VoxCPM2'))"
$PY -c "import importlib.metadata as m; print({k: m.version(k) for k in ['voxcpm','torch','torchcodec','transformers']})"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
