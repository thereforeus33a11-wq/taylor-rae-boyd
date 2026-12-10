#!/bin/sh
# Start the ZONOS3-Mini CUDA server (127.0.0.1:1919) and wait (the first start JIT-compiles kernels for minutes).
# Writes /workspace/taylor/voice7/smoke/z3/{capabilities,controls,speakers}.json. Prints Z3-SERVER-UP or Z3-SERVER-FAILED.
# Extra server flags can be passed as arguments (e.g. --memory-ratio 0.3). Z3_ATTN=fi switches the attention backend.
. /workspace/taylor/voice7/inst/env7.sh
O=/workspace/taylor/voice7/smoke/z3; mkdir -p $O
CU=/usr/local/cuda-12.8; [ -d $CU ] || CU=$(ls -d /usr/local/cuda-12* /usr/local/cuda-13* /usr/local/cuda 2>/dev/null | sort -V | tail -n 1)
export CUDA_HOME=$CU PATH=$CU/bin:/root/tl/ZONOS3-Mini/.venv/bin:$PATH UV_NO_SYNC=1 UV_FROZEN=1 \
       UV_PROJECT_ENVIRONMENT=/root/tl/ZONOS3-Mini/.venv UV_CACHE_DIR=/root/tl/uvc-z3
# Blackwell sm_120 is not Hopper: env.sh would switch on two Hopper-only kernels (SonicMoE quack GEMM, FLA TileLang)
# for any compute capability >= 9, so force the portable Triton kernels there, and use FlashInfer attention (the
# default "fa" backend is FlashAttention-3, Hopper-only). Override with Z3_ATTN / FLA_TILELANG / ZONOS3_USE_TRAINING_SONIC_EXPERTS.
CC=$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader | head -n 1)
case "$CC" in 9.*) A=${Z3_ATTN:-fa} ;; *) A=${Z3_ATTN:-fi}; export FLA_TILELANG=${FLA_TILELANG:-0} ZONOS3_USE_TRAINING_SONIC_EXPERTS=${ZONOS3_USE_TRAINING_SONIC_EXPERTS:-0} ;; esac
echo "CUDA_HOME=$CUDA_HOME cc=$CC attention=$A FLA_TILELANG=${FLA_TILELANG:-auto} SONIC=${ZONOS3_USE_TRAINING_SONIC_EXPERTS:-auto} extra=$*"
cd /root/tl/ZONOS3-Mini
EXTRA="--attention-backend $A $*"
setsid nohup bash servers/sgl/scripts/serve.sh $EXTRA > /workspace/taylor/voice7/logs/z3_server.log 2>&1 < /dev/null &
for i in $(seq 1 120); do
  if curl -sf http://127.0.0.1:1919/v2/capabilities > $O/capabilities.json; then
    curl -sf http://127.0.0.1:1919/v2/controls > $O/controls.json
    curl -sf http://127.0.0.1:1919/v2/speakers > $O/speakers.json
    nvidia-smi --query-gpu=memory.used --format=csv,noheader
    echo "up after $((i * 10)) s"; echo Z3-SERVER-UP; exit 0
  fi
  pgrep -f 'serve.sh|zonos3_sgl|zonos3' > /dev/null || { echo 'server process gone'; break; }
  sleep 10
done
tail -n 60 /workspace/taylor/voice7/logs/z3_server.log; echo Z3-SERVER-FAILED; exit 1
