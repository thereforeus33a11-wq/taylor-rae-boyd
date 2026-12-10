#!/bin/sh
# qwen-env Python for the v2 scripts, with qwen-env's pip CUDA libraries on the loader path: faster-whisper
# (ctranslate2 4.9) dlopens libcublas.so.12 and cuDNN 9, which live in qwen-env's nvidia/* packages, not in the system
# (the accent bake-off hit "libcublas.so.12 not found" without this). Usage: sh qpy.sh <script.py> [args]  (runs in scripts/)
. /workspace/taylor/env.sh
N=/workspace/taylor/qwen-env/lib/python3.12/site-packages/nvidia
export LD_LIBRARY_PATH=$N/cublas/lib:$N/cudnn/lib:$N/cuda_runtime/lib:${LD_LIBRARY_PATH:-}
cd /workspace/taylor/scripts
exec /workspace/taylor/qwen-env/bin/python "$@"
