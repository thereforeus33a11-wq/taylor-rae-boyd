#!/bin/sh
# Step 0 after every pod (re)start: system packages and uv (the container disk is wiped after a stop).
set -e
. /workspace/taylor/voice12/inst/env12.sh
export DEBIAN_FRONTEND=noninteractive
date
need=""
for c in git git-lfs ffmpeg curl sox espeak-ng make gcc; do command -v $c >/dev/null || need=1; done
[ -f /usr/include/sndfile.h ] || need=1
if [ -n "$need" ]; then
  apt-get update -q && apt-get install -y -q git git-lfs ffmpeg curl libsndfile1 libsndfile1-dev sox build-essential espeak-ng
fi
command -v uv >/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh || python3 -m pip install -q uv; }
printf 'torch==2.8.0\ntorchaudio==2.8.0\ntorchvision==0.23.0\n' > /root/tl/torch28.txt
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
df -h / /workspace | tail -n 2
ls -d /usr/local/cuda* 2>/dev/null || echo 'no /usr/local/cuda*'
uv --version; python3 --version; espeak-ng --version | head -n 1
date; echo BASE-DONE
