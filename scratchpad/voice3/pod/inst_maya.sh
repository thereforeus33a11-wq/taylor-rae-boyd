#!/bin/sh
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
date
[ -d /root/tl/maya-env ] || uv venv -q -p 3.12 /root/tl/maya-env
uv pip install -q --python /root/tl/maya-env/bin/python torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python /root/tl/maya-env/bin/python transformers==4.57.1 accelerate snac soundfile numpy
/root/tl/maya-env/bin/python -c "import torch,snac,transformers;print('torch',torch.__version__,torch.cuda.is_available())"
/root/tl/maya-env/bin/hf download maya-research/maya1 > /dev/null
/root/tl/maya-env/bin/hf download hubertsiuzdak/snac_24khz > /dev/null
date; echo INSTALL-DONE
