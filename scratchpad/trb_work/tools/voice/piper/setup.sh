#!/usr/bin/env bash
# Taylor's voice, pod setup (one GPU). Piper 1.8 trains the small voice that runs on the phone and faster-whisper checks
# every clip (train.sh and export.sh need these). Qwen3-TTS (Apache-2.0) is the earlier voice-design engine (optional). Everything goes under /workspace/taylor, so
# nothing else on this pod is touched. Log: /workspace/taylor/logs/setup.log. Ends with SETUP-DONE.
set -euxo pipefail
T=/workspace/taylor; mkdir -p $T/logs $T/models $T/out
# Python environments go on the pod's fast local disk (the network volume is slow with many small files);
# $T/qwen-env and $T/piper-env are links to them. A new pod needs setup.sh again (the models stay on the volume).
L=/root/tl; mkdir -p $L
# Hugging Face models also go on the local disk: the first download into the network volume hung (2026-12-04).
# Every later step sources $T/env.sh so it finds them there.
printf 'export HF_HOME=/root/tl/hf HF_HUB_ENABLE_HF_TRANSFER=0\n' > $T/env.sh; source $T/env.sh
export DEBIAN_FRONTEND=noninteractive UV_CACHE_DIR=$L/uvcache UV_LINK_MODE=copy
command -v espeak-ng >/dev/null && command -v sox >/dev/null || { apt-get update -q && apt-get install -y -q build-essential ffmpeg git sox libsndfile1 espeak-ng; }
python3 -m pip install -q uv || pip install -q uv

# Optional: Qwen3-TTS VoiceDesign (a voice from a description) and Base (keeps that exact voice for every line).
# This env also holds faster-whisper, which mood_check.py and the clip checks use.
[ -x $L/qwen-env/bin/python ] || uv venv -q -p 3.12 $L/qwen-env; ln -sfn $L/qwen-env $T/qwen-env; QP=$T/qwen-env/bin/python
uv pip install -q --python $QP torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $QP qwen-tts soundfile faster-whisper jiwer numpy hf_transfer
$QP - <<'PY'
from huggingface_hub import snapshot_download
for r in ["Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", "Qwen/Qwen3-TTS-12Hz-1.7B-Base", "Systran/faster-whisper-large-v3"]:
    print(snapshot_download(r))
PY
$QP -c "import qwen_tts, inspect; M=qwen_tts.Qwen3TTSModel; print([n for n in dir(M) if n.startswith(('generate','create'))])"

# Piper 1.8 (same commit as the earlier phone voice), English via espeak-ng
cd $T; [ -d piper1-gpl ] || git clone -q https://github.com/OHF-voice/piper1-gpl.git
cd piper1-gpl && git checkout -q 46c3c71
[ -x $L/piper-env/bin/python ] || uv venv -q -p 3.11 $L/piper-env; ln -sfn $L/piper-env $T/piper-env; PP=$T/piper-env/bin/python
uv pip install -q --python $PP torch==2.7.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PP 'scikit-build<1' 'cmake>=3.18,<4' cython
# the isolated build would pull the newest scikit-build, which refuses this editable install: pin the build tools too
printf 'scikit-build<1\ncmake>=3.18,<4\n' > $L/build-constraints.txt
uv pip install -q --python $PP --build-constraints $L/build-constraints.txt -e '.[train]' torch==2.7.1 sherpa-onnx onnx onnxruntime soundfile 'scikit-build<1' 'cmake>=3.18,<4'
( source $T/piper-env/bin/activate && ./build_monotonic_align.sh && python setup.py build_ext --inplace )
sed -i "s#/w/piper1-gpl#$T/piper1-gpl#" $T/scripts/mos_patch.py && $PP $T/scripts/mos_patch.py
# warm start: an English Piper voice, hifi_tts_92 medium (CC BY 4.0); his own timbre comes from his data
mkdir -p $T/piper-base && cd $T/piper-base
PB="https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/en/en_US/hifi_tts_92/medium"
[ -s base.ckpt ] || curl -sS -L --retry 5 -o base.ckpt "$PB/epoch=3642-val_mel=0.3319.ckpt"
echo "1cf854279c5cd05edab8f749e9f17247adab05c73348edd74f75ab85f2b72c28  base.ckpt" | sha256sum -c
nvidia-smi --query-gpu=name,memory.total --format=csv
echo SETUP-DONE
