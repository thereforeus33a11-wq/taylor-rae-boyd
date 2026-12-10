#!/bin/sh
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
U=/usr/local/bin/uv; PY=/root/tl/dia2-env/bin/python
date; cd /root/tl/dia2 && git log -1 --format='%H %cd'
UV_PROJECT_ENVIRONMENT=/root/tl/dia2-env $U sync -q --frozen --python 3.12
$PY -c "import torch, transformers, dia2; print('torch', torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0), 'tf', transformers.__version__)"
$PY -c "from huggingface_hub import snapshot_download as s; print(s('nari-labs/Dia2-2B'))"
date; echo INSTALL-DONE
