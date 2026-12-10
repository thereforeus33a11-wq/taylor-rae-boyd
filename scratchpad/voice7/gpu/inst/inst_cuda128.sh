#!/bin/sh
# CUDA 12.8 compiler + headers at /usr/local/cuda-12.8 for the ZONOS3 JIT kernels (the image only has CUDA 13.2).
set -e
export DEBIAN_FRONTEND=noninteractive
date
[ -x /usr/local/cuda-12.8/bin/nvcc ] || apt-get install -y -q cuda-nvcc-12-8 cuda-cudart-dev-12-8 cuda-nvrtc-dev-12-8 \
  libcublas-dev-12-8 cuda-cccl-12-8 cuda-driver-dev-12-8 cuda-profiler-api-12-8 cuda-nvtx-12-8 libcurand-dev-12-8
/usr/local/cuda-12.8/bin/nvcc --version | tail -n 2
df -h / | tail -n 1; date; echo CUDA128-DONE
