# env11.sh: sourced by voice11 pod scripts. /root/tl is wiped after a stop; /workspace persists.
[ -f /workspace/taylor/env.sh ] && . /workspace/taylor/env.sh
mkdir -p /root/tl/hf /workspace/taylor/voice11/logs
export HF_HOME=/root/tl/hf HF_HUB_ENABLE_HF_TRANSFER=0 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 V11=/workspace/taylor/voice11 V10=/workspace/taylor/voice10 V9=/workspace/taylor/voice9
export PATH=/root/.local/bin:/usr/local/bin:$PATH
