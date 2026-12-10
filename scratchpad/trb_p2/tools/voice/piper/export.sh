#!/usr/bin/env bash
# Step 4 (v2): export his mood voice to ONNX for the phone, tune each mood's runtime settings with the meter, and test.
#  1. ONNX export (inputs: input, input_lengths, scales, sid when trained with moods).
#  2. mood_test.py: held-out lines in every mood, spoken the phone's way (phone ids + ONNX Runtime, per sentence),
#     over a small grid of noise_scale / noise_w (and length_scale for a single-speaker model).
#  3. mood_check.py (not in this repo: the earlier one needed the her-era moodvoice.py; write one for his moods):
#     Whisper + the meter pick, per mood, the setting closest to how that mood sounds in the training
#     data while staying intelligible; writes "moods" {mood: sid + settings} and sets "inference" to sunny's into
#     taylor.onnx.json (piper.js already reads "inference"; "moods" is for runtime_mood_patch.md). Only the six
#     runtime moods get settings (test_lines_v2.tsv has no plain lines); plain keeps its sid in speaker_id_map, unused.
#  4. Optional sherpa-onnx copy + int8 + its test (non-fatal; the phone uses piper.js, not sherpa).
# Out: /workspace/taylor/out/phone2/ (taylor.onnx + taylor.onnx.json for app/vendor/voice/, moodtest/, mood_check.txt)
# Env: CK=<checkpoint> (default: newest last.ckpt of train.sh v2).
set -euo pipefail
T=/workspace/taylor; W=$T/piper-out2; O=$T/out/phone2; S=$T/scripts
source $T/env.sh; source $T/piper-env/bin/activate; cd $T/piper1-gpl
CK=${CK:-$(ls -t $W/lightning_logs/version_*/checkpoints/last.ckpt | head -1)}; echo "checkpoint $CK"
mkdir -p $O/sherpa
python -m piper.train.export_onnx --checkpoint "$CK" --output-file $O/en_US-taylor-medium.onnx
cp $W/en_US-taylor-medium.onnx.json $O/
rm -rf $O/moodtest
python $S/mood_test.py $O/en_US-taylor-medium.onnx $O/en_US-taylor-medium.onnx.json $S/test_lines_v2.tsv \
  $S/test_ids_v2.tsv $O/moodtest
sh $S/qpy.sh $S/mood_check.py $O/moodtest $O/en_US-taylor-medium.onnx.json $T/out/ds2 $S/test_lines_v2.tsv \
  | tee $O/mood_check.txt
cp $O/en_US-taylor-medium.onnx $O/taylor.onnx; cp $O/en_US-taylor-medium.onnx.json $O/taylor.onnx.json
# (set -e is off inside a "|| fallback" list, so the steps are chained with && explicitly)
{ python $S/sherpa_meta.py $O/en_US-taylor-medium.onnx $O/en_US-taylor-medium.onnx.json $O/sherpa &&
  python -c "
from onnxruntime.quantization import quantize_dynamic, QuantType
quantize_dynamic('$O/sherpa/model.onnx', '$O/sherpa/model.int8.onnx', weight_type=QuantType.QUInt8)" &&
  { cp -r "$(python -c "import piper, os; print(os.path.join(os.path.dirname(piper.__file__), 'espeak-ng-data'))")" $O/sherpa/ 2>/dev/null ||
    cp -r /usr/lib/x86_64-linux-gnu/espeak-ng-data $O/sherpa/; } &&
  python $S/phone_test.py $O/sherpa $S/test_lines.txt $O/test | tee $O/test.txt; } || echo "sherpa-onnx copy/test failed (optional: the phone uses piper.js + ONNX Runtime; see setup_moods.sh)"
ls -la $O/taylor.onnx $O/taylor.onnx.json
echo EXPORT-DONE
