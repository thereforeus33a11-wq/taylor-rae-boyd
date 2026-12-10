#!/bin/sh
# meter_pod.sh OUT.jsonl file...: the voice8 youth meter (identical code, copied to build_lowher/meter) run on the pod CPU
# with the helper venv (numpy, scipy, parselmouth; ffmpeg on PATH), python -I. Same output as the local run.
OUT=$1; shift
cd /workspace/taylor/voice11/build_lowher/meter && OMP_NUM_THREADS=32 OPENBLAS_NUM_THREADS=32 MKL_NUM_THREADS=32 /root/tl/help-env/bin/python -I youth_meter.py "$@" > $OUT 2> $OUT.err
echo METER-DONE $OUT $(wc -l < $OUT)
