#!/bin/sh
# Measuring env: faster-whisper large-v3 (ASR), WavLM-SV (same-voice check), Praat (pitch, liveliness), jiwer.
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvc-chk UV_LINK_MODE=copy
PY=/root/tl/chk-env/bin/python; C=/root/tl/torch28.txt
date
[ -d /root/tl/chk-env ] || uv venv -q -p 3.12 /root/tl/chk-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY -c $C faster-whisper transformers==4.57.1 praat-parselmouth jiwer librosa soundfile scipy numpy pyloudnorm huggingface_hub
$PY - <<'PY'
from huggingface_hub import snapshot_download
for r in ["Systran/faster-whisper-large-v3", "microsoft/wavlm-base-plus-sv"]: print(snapshot_download(r))
PY
sh /workspace/taylor/alive/scripts/run.sh chk -c "
import numpy as np, torch
from faster_whisper import WhisperModel
m = WhisperModel('large-v3', device='cuda', compute_type='float16')
print('whisper ok', list(m.transcribe(np.zeros(16000, dtype=np.float32), language='en')[0]))
from transformers import AutoFeatureExtractor, WavLMForXVector
fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').cuda().eval()
x = fe(np.random.randn(32000).astype('float32') * 0.1, sampling_rate=16000, return_tensors='pt').to('cuda')
print('wavlm ok', tuple(sv(**x).embeddings.shape), 'torch', torch.__version__, torch.cuda.get_device_name(0))
import parselmouth, jiwer; print('praat ok')
"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
