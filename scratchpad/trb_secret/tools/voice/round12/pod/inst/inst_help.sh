#!/bin/sh
# Helper / measuring env: faster-whisper (large-v3 + large-v3-turbo), speechbrain ECAPA (speechbrain/spkrec-ecapa-voxceleb),
# WavLM-base-plus-SV, praat-parselmouth, pyworld, librosa, soundfile, jiwer, and the espeak wav2vec2 phoneme CTC model
# (facebook/wav2vec2-lv-60-espeak-cv-ft) with phonemizer + espeak-ng (GPL-3.0; measurement only, never in outputs).
# av<16: faster-whisper 1.2.1 passes metadata_errors to av.open, which av 16 removed.
set -e
. /workspace/taylor/voice12/inst/env12.sh
export UV_CACHE_DIR=/root/tl/uvc-help
PY=/root/tl/help-env/bin/python; C=/root/tl/torch28.txt
date
[ -d /root/tl/help-env ] || uv venv -q -p 3.12 /root/tl/help-env
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY -c $C faster-whisper 'transformers==4.57.*' speechbrain==1.0.3 praat-parselmouth pyworld \
  librosa soundfile scipy numpy jiwer pyloudnorm phonemizer 'huggingface_hub<1.0' pandas 'av<16'
$PY - <<'PY'
from huggingface_hub import snapshot_download as s
for r in ["Systran/faster-whisper-large-v3", "deepdml/faster-whisper-large-v3-turbo-ct2", "microsoft/wavlm-base-plus-sv",
          "speechbrain/spkrec-ecapa-voxceleb", "facebook/wav2vec2-lv-60-espeak-cv-ft"]:
    print(s(r))
PY
$PY -c "import importlib.metadata as m; print({k: m.version(k) for k in ['torch','faster-whisper','ctranslate2','transformers','speechbrain','praat-parselmouth','pyworld','librosa','phonemizer']})"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
