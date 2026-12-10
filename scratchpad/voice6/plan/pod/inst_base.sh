#!/bin/sh
# Step 0 after the pod boots (/root/tl and system packages are gone after a stop; /workspace persists).
set -e
. /workspace/taylor/env.sh
export DEBIAN_FRONTEND=noninteractive
date
command -v git >/dev/null && command -v ffmpeg >/dev/null && command -v curl >/dev/null || {
  apt-get update -q && apt-get install -y -q git git-lfs ffmpeg curl libsndfile1 build-essential; }
command -v uv >/dev/null || python3 -m pip install -q uv
mkdir -p /root/tl /workspace/taylor/alive/logs
printf 'torch==2.8.0\ntorchaudio==2.8.0\ntorchvision==0.23.0\n' > /root/tl/torch28.txt
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
df -h / /workspace | tail -n 2
ls -d /usr/local/cuda* 2>/dev/null || echo 'no /usr/local/cuda*'
uv --version; python3 --version
date; echo BASE-DONE
