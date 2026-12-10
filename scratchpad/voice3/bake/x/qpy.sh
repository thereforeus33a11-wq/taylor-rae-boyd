#!/bin/sh
# qwen-env python with the pip CUDA libs on the loader path (faster-whisper / ctranslate2 needs libcublas.so.12)
. /workspace/taylor/env.sh
N=/root/tl/qwen-env/lib/python3.12/site-packages/nvidia
export LD_LIBRARY_PATH=$N/cublas/lib:$N/cudnn/lib:$N/cuda_runtime/lib:${LD_LIBRARY_PATH:-}
cd /workspace/taylor/accent
exec /root/tl/qwen-env/bin/python "$@"
