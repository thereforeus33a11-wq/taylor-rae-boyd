#!/bin/sh
# gpuwait.sh: block until the GPU has >= 30000 MiB free (another builder shares this pod). Max 60 min.
n=0
while [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -lt 30000 ]; do
  echo "GPU busy, waiting"; sleep 30; n=$((n+1)); [ $n -gt 120 ] && echo GPU-WAIT-TIMEOUT && exit 1
done
