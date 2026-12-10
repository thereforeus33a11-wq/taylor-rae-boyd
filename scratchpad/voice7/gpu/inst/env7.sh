# env7.sh: sourced by every voice7 install / run script (pod side). /root/tl is wiped after a stop; /workspace persists.
[ -f /workspace/taylor/env.sh ] && . /workspace/taylor/env.sh
mkdir -p /root/tl/hf /workspace/taylor/voice7/logs /workspace/taylor/voice7/smoke
export HF_HOME=/root/tl/hf HF_HUB_ENABLE_HF_TRANSFER=0 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 V7=/workspace/taylor/voice7
export PATH=/root/.local/bin:/usr/local/bin:$PATH
