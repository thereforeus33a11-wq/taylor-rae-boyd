#!/bin/sh
# meter13.sh TAG LISTFILE [NPROC]: youth meter (hash-matched copy of voice8/meter, tools/meter) on every path in LISTFILE,
# NPROC parallel CPU processes, JSON lines -> res/meter/TAG_<k>.jsonl. Weights downloaded once to /root/tl/age.safetensors.
cd /workspace/taylor/voice13; . inst/env13.sh
TAG=$1; LIST=$2; N=${3:-8}; mkdir -p res/meter /root/tl/mtmp
W=/root/tl/age.safetensors
[ -s $W ] || curl -sS -L --retry 5 -o $W https://huggingface.co/audeering/wav2vec2-large-robust-6-ft-age-gender/resolve/main/model.safetensors
split -n l/$N -d $LIST /root/tl/mtmp/${TAG}_
for f in /root/tl/mtmp/${TAG}_*; do k=${f##*_}
  OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 xargs -a $f /root/tl/help-env/bin/python -I tools/meter/youth_meter.py --age-weights $W > res/meter/${TAG}_$k.jsonl 2> res/meter/${TAG}_$k.err &
done
wait; echo "METER-DONE $TAG $(cat res/meter/${TAG}_*.jsonl | wc -l) $(date -u +%T)"
