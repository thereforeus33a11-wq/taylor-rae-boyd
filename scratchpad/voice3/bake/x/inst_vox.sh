#!/bin/sh
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
date
[ -d /root/tl/voxcpm-env ] || uv venv -q -p 3.12 /root/tl/voxcpm-env
uv pip install -q --python /root/tl/voxcpm-env/bin/python torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python /root/tl/voxcpm-env/bin/python voxcpm==2.0.3 soundfile
/root/tl/voxcpm-env/bin/python -c "import torch,voxcpm;print('torch',torch.__version__,torch.cuda.is_available())"
/root/tl/voxcpm-env/bin/hf download openbmb/VoxCPM2 > /dev/null
date; echo INSTALL-DONE
