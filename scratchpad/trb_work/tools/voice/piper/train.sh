#!/usr/bin/env bash
# Step 3 (v2): train his phone voice (Piper medium, English), warm-started from hifi_tts_92 (CC BY 4.0), on the mood
# dataset from dataset.py v2. Each of his six moods is a Piper "speaker" (sunny = 0, then tease, bright, flare, firm,
# sleepy), plus a seventh, plain (6): the ~600 textbook coverage sentences, spoken from sunny's reference. plain trains
# the shared weights (text encoder, flow, decoder) on more phoneme contexts but keeps that prose out of sunny's own
# embedding; the phone never selects it. One voice, one set of weights, and a small learned mood embedding that steers
# durations, pitch/energy (flow) and voice quality (decoder). piper1-gpl 46c3c71 warm-starts a multi-speaker model from the single-speaker
# base by copying every matching weight and ZEROING the new speaker-conditioning layers, so training starts exactly as
# the base voice for every mood and learns the moods apart from there (lightning.py _zero_fresh_speaker_conditioning).
# The phone keeps working without any app change: piper.js sends sid 0 (sunny) when the model has a sid input.
#
# Env: EPOCHS (default 600), RESUME=<last.ckpt> continues a stopped run (the warm start is skipped on resume),
#      MOODS=1 (default) moods as speakers | MOODS=0 single speaker on the same expressive data (fallback; then the
#      phone's per-mood runtime settings do the mood work), GIN (speaker-embedding size, default 256: ~half the extra
#      phone-model size of Piper's default 512, plenty for seven moods of one voice).
# The phoneme ids come from the phone's own phonemizer + his spelling normalizer (phone_ids_v2.tsv), not the pod's
# espeak, so they match on the phone.
set -euo pipefail
T=/workspace/taylor; D=$T/out/ds2; W=$T/piper-out2
source $T/piper-env/bin/activate; cd $T/piper1-gpl
mkdir -p $W $T/piper-cache2
if [ "${MOODS:-1}" = 1 ]; then
  CSV=$D/metadata_ids.csv
  NS=$(cut -d'|' -f2 $CSV | awk '!seen[$0]++' | wc -l)
  FIRST=$(head -1 $CSV | cut -d'|' -f2)
  [ "$FIRST" = sunny ] || { echo "metadata_ids.csv must start with sunny lines (speaker 0), starts with $FIRST"; exit 1; }
  echo "moods (speaker ids in this order): $(cut -d'|' -f2 $CSV | awk '!seen[$0]++' | tr '\n' ' ')"
  echo "lines per mood: $(cut -d'|' -f2 $CSV | sort | uniq -c | awk '{printf "%s %s  ", $2, $1}')"
  SPK="--model.num_speakers $NS --model.gin_channels ${GIN:-256}"
else
  CSV=$D/metadata_ids_single.csv; SPK=""
fi
echo "=== $(date -u +%H:%M:%S) fit epochs=${EPOCHS:-600} moods=${MOODS:-1} lines=$(wc -l < $CSV)"
python -m piper.train fit \
  --data.voice_name taylor --data.csv_path $CSV --data.dataset_type phoneme_ids --data.audio_dir $D/wavs \
  --model.sample_rate 22050 --data.espeak_voice en-us \
  --data.cache_dir $T/piper-cache2 --data.config_path $W/en_US-taylor-medium.onnx.json \
  --data.batch_size 32 --data.num_workers 8 --data.validation_split 0.03 $SPK \
  --model.warmstart_ckpt $T/piper-base/base.ckpt --model.mos_metric none \
  --trainer.max_epochs ${EPOCHS:-600} --trainer.devices 1 --trainer.precision 32 \
  --trainer.check_val_every_n_epoch 20 --trainer.default_root_dir $W ${RESUME:+--ckpt_path $RESUME}
echo "=== $(date -u +%H:%M:%S) TRAIN-DONE"
