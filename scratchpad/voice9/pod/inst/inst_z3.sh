#!/bin/sh
# ZONOS3-Mini (weights Apache-2.0, code MIT). uv sync from its lock; if the locked torch lacks Blackwell kernels
# (sm_120), torch 2.8 cu128 replaces it, and later runs use the venv directly (UV_NO_SYNC) so uv never reverts it.
# The optional espeak phonemizer group (GPL-3.0) is NOT installed.
set -e
. /workspace/taylor/voice9/inst/env9.sh
export UV_CACHE_DIR=/root/tl/uvc-z3 UV_PROJECT_ENVIRONMENT=/root/tl/ZONOS3-Mini/.venv
date
cd /root/tl && { [ -d ZONOS3-Mini ] || git clone -q --recurse-submodules https://github.com/Zyphra/ZONOS3-Mini; }
cd /root/tl/ZONOS3-Mini && git log -1 --format='commit %H %cd' && git submodule status | head
uv sync -q --locked --all-packages
PY=.venv/bin/python
$PY -c "import torch; print('locked torch', torch.__version__, torch.version.cuda, torch.cuda.get_arch_list())"
if ! $PY -c "import torch, sys; sys.exit(0 if 'sm_120' in torch.cuda.get_arch_list() or torch.cuda.get_device_capability()[0] < 12 else 1)"; then
  echo 'locked torch has no sm_120 kernels: installing torch 2.8.0 cu128 into the venv'
  uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
fi
$PY -c "import torch; x = torch.ones(4, device='cuda'); print('cuda ok', torch.__version__, torch.cuda.get_device_name(0), float((x * 2).sum()))"
# weights (lm/, the default autoencoder decoder, speaker_encoders/; about 9 GB) download on first use into HF_HOME
grep -n -A14 -i 'ControlSpan:' servers/api/openapi.yaml | head -n 30 || true
ls assets/steering 2>/dev/null | head -n 40
ls assets/default_voices 2>/dev/null | head -n 5
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
