#!/usr/bin/env bash
# Extra install for the v2 (moods) pipeline. Run once after setup.sh, before dataset.py. Touches only /workspace/taylor
# and the two Python environments setup.sh made. Ends with MOODS-SETUP-DONE.
#  - microsoft/wavlm-base-plus-sv: the speaker-verification model that keeps every mood reference and every take
#    the same person (license not checked here: read its model card before shipping anything built with it)
#    (moodvoice.Judge). Needs no new package: transformers is already in qwen-env (qwen-tts uses it).
#  - praat-parselmouth (GPL-3.0, Praat): the blandness meter's pitch/timing measures, for the prosody gate.
#  - sherpa-onnx < 2 in piper-env: 2.x dropped the espeak-ng phonemizer that export.sh's sherpa test needs
#    (only that optional test uses it; the phone itself runs piper.js + ONNX Runtime).
set -euxo pipefail
T=/workspace/taylor; source $T/env.sh
QP=$T/qwen-env/bin/python; PP=$T/piper-env/bin/python
python3 -m pip install -q uv 2>/dev/null || true
uv pip install -q --python $QP praat-parselmouth==0.4.7
$QP - <<'PY'
from huggingface_hub import snapshot_download
print(snapshot_download("microsoft/wavlm-base-plus-sv"))
import torch, parselmouth, numpy as np
from transformers import AutoFeatureExtractor, WavLMForXVector
fe = AutoFeatureExtractor.from_pretrained("microsoft/wavlm-base-plus-sv")
sv = WavLMForXVector.from_pretrained("microsoft/wavlm-base-plus-sv").eval()
x = [np.random.default_rng(0).standard_normal(16000).astype("float32") * 0.05] * 2
e = sv(**fe(x, sampling_rate=16000, padding=True, return_attention_mask=True, return_tensors="pt")).embeddings
print("wavlm-sv ok", tuple(e.shape), "parselmouth", parselmouth.__version__)
PY
if [ -x $PP ]; then
  v=$($PP -c "import sherpa_onnx; print(sherpa_onnx.__version__)" 2>/dev/null || echo none)
  case "$v" in 1.*) echo "sherpa-onnx $v ok";; *) uv pip install -q --python $PP 'sherpa-onnx==1.12.40';; esac
  uv pip install -q --python $PP praat-parselmouth==0.4.7
fi
echo MOODS-SETUP-DONE
