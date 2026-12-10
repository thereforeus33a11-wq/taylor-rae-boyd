#!/bin/sh
# Ming-3.0-tts-0.5b (MIT). Its requirements pin torch 2.6: install them on torch 2.8 cu128 via an override.
# pynini (text normalisation) and flash-attn are optional and left out. The tiny MoE model is not used (cu118 only).
set -e
. /workspace/taylor/env.sh
export UV_CACHE_DIR=/root/tl/uvc-ming UV_LINK_MODE=copy
PY=/root/tl/ming-env/bin/python
date
cd /root/tl && { [ -d Ming-3.0-tts ] || git clone -q https://github.com/inclusionAI/Ming-3.0-tts.git; }
cd /root/tl/Ming-3.0-tts && git log -1 --format='commit %H %cd'
[ -d /root/tl/ming-env ] || uv venv -q -p 3.10 /root/tl/ming-env
grep -v -i -E '^\s*(torch|torchaudio|torchvision|pynini|flash[-_]attn)\b' requirements.txt > /root/tl/ming-req.txt
uv pip install -q --python $PY torch==2.8.0 torchaudio==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PY --override /root/tl/torch28.txt -r /root/tl/ming-req.txt soundfile huggingface_hub
$PY -c "import torch, transformers; print('torch', torch.__version__, torch.cuda.is_available(), 'transformers', transformers.__version__)"
MP=$($PY -c "from huggingface_hub import snapshot_download as s; print(s('inclusionAI/Ming-3.0-tts-0.5b'))")
echo "model $MP"; echo "$MP" > /root/tl/ming_model_path
$PY tools/preflight.py --model_path "$MP" || echo 'PREFLIGHT FAILED (see above)'
cd /root/tl/Ming-3.0-tts && $PY -c "import ming_tts, inspect; print(inspect.signature(ming_tts.MingTTS.synthesize))"
uv cache clean -q || true
df -h / | tail -n 1; date; echo INSTALL-DONE
