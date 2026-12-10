#!/bin/sh
# VoxCPM2 (Apache-2.0): voice design of the master timbre, mood references, arms V1/V2.
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvc-vox UV_LINK_MODE=copy
PY=/root/tl/vox-env/bin/python
date
[ -d /root/tl/vox-env ] || uv venv -q -p 3.12 /root/tl/vox-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY -c /root/tl/torch28.txt voxcpm==2.0.3 soundfile huggingface_hub
$PY -c "import torch, voxcpm; print('torch', torch.__version__, torch.cuda.is_available(), torch.cuda.get_arch_list())"
$PY -c "from huggingface_hub import snapshot_download as s; print(s('openbmb/VoxCPM2'))"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
