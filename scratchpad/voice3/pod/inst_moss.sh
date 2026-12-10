#!/bin/sh
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
date; cd /root/tl
[ -d MOSS-TTS ] || git clone -q https://github.com/OpenMOSS/MOSS-TTS.git
cd MOSS-TTS && git log -1 --format='%H %cd' && cd ..
[ -d moss-env ] || uv venv -q -p 3.12 /root/tl/moss-env
uv pip install -q --python /root/tl/moss-env/bin/python --torch-backend cu128 -e "/root/tl/MOSS-TTS[torch-runtime]" soundfile
/root/tl/moss-env/bin/python -c "import torch;print('torch',torch.__version__,torch.cuda.is_available())"
/root/tl/moss-env/bin/hf download OpenMOSS-Team/MOSS-VoiceGenerator > /dev/null
date; echo INSTALL-DONE
