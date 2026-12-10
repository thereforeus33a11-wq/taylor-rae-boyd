#!/bin/sh
# Start the ZONOS3 CUDA server (127.0.0.1:1919) and wait for it (JIT compiles take minutes). Writes
# /workspace/taylor/alive/z3/{capabilities,controls}.json. Prints Z3-SERVER-UP or Z3-SERVER-FAILED.
. /workspace/taylor/env.sh
O=/workspace/taylor/alive/z3; mkdir -p $O
CU=/usr/local/cuda-12.8; [ -d $CU ] || CU=$(ls -d /usr/local/cuda-12* 2>/dev/null | sort -V | tail -n 1)
export CUDA_HOME=$CU PATH=$CU/bin:/root/tl/ZONOS3-Mini/.venv/bin:$PATH UV_NO_SYNC=1 UV_FROZEN=1 \
       UV_PROJECT_ENVIRONMENT=/root/tl/ZONOS3-Mini/.venv UV_CACHE_DIR=/root/tl/uvc-z3
echo "CUDA_HOME=$CUDA_HOME ATTN=${Z3_ATTN:-default}"
cd /root/tl/ZONOS3-Mini
if [ -n "$Z3_ATTN" ]; then EXTRA="--attn $Z3_ATTN"; else EXTRA=""; fi
setsid nohup sh servers/sgl/scripts/serve.sh $EXTRA > /workspace/taylor/alive/logs/z3_server.log 2>&1 < /dev/null &
for i in $(seq 1 90); do
  if curl -sf http://127.0.0.1:1919/v2/capabilities > $O/capabilities.json; then
    curl -sf http://127.0.0.1:1919/v2/controls > $O/controls.json
    nvidia-smi --query-gpu=memory.used --format=csv,noheader
    echo Z3-SERVER-UP; exit 0
  fi
  pgrep -f serve.sh > /dev/null || pgrep -f zonos3 > /dev/null || { echo 'server process gone'; break; }
  sleep 10
done
tail -n 40 /workspace/taylor/alive/logs/z3_server.log; echo Z3-SERVER-FAILED; exit 1
