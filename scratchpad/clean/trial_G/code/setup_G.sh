#!/bin/bash
# Trial G (clean master) setup on canon pod B, all under /root/art/clean_G (pod A could not start: no free GPU on its host).
# Own venv (system torch from the image), own ComfyUI + style-adapter nodes, and only the weights G needs:
# anime painting model (SDXL Illustrious family), anime line-art and tile control nets, style adapter + image encoder.
# Idempotent. Never touches anything outside /root/art/clean_G (fetch.py is only read from /root/art/setup).
set -u
G=/root/art/clean_G; M=$G/models
export HF_HOME=$G/hf HF_XET_HIGH_PERFORMANCE=1 UV_CACHE_DIR=$G/uvcache PIP_CACHE_DIR=$G/pipcache
mkdir -p $G/logs $M
T0=$(date +%s); st() { echo "$(date -u +%FT%TZ) +$(( $(date +%s) - T0 ))s $*"; }
st "begin; free on art disk: $(df -h /root/art | tail -1 | awk '{print $4}')"
V=$G/venv; PY=$V/bin/python
[ -x $PY ] || python3 -m venv --system-site-packages $V
cd $G
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI.git
grep -viE '^(torch|torchvision|torchaudio)([<>=~ ]|$)' ComfyUI/requirements.txt > $G/comfy_reqs.txt
uv pip install --python $PY -q -r $G/comfy_reqs.txt "huggingface_hub[hf_xet]" opencv-python-headless && st "OK reqs" || st "FAIL reqs"
$PY -c "import torch;print('torch',torch.__version__,torch.cuda.is_available())"
cd ComfyUI/custom_nodes
[ -d ComfyUI_IPAdapter_plus ] || git clone -q --depth 1 https://github.com/cubiq/ComfyUI_IPAdapter_plus.git
cd $G
F="$PY /root/art/setup/fetch.py"
$F John6666/wai-nsfw-illustrious-sdxl-v150-sdxl $M/wai15 '*.json' '*.txt' 'text_encoder/*' 'text_encoder_2/*' 'tokenizer/*' 'tokenizer_2/*' 'unet/*' 'vae/*' 'scheduler/*'
for n in lineart_anime tile; do
  $F Eugeoter/noob-sdxl-controlnet-$n $M/cn_$n 'config.json' 'diffusion_pytorch_model.fp16.safetensors'
done
$F subby2006/noob-ipa $M/ipadapter '*.safetensors'
$F h94/IP-Adapter $M/clip_vision 'sdxl_models/image_encoder/model.safetensors' 'sdxl_models/image_encoder/config.json'
C=$G/ComfyUI/models
mkdir -p $C/diffusers $C/controlnet $C/ipadapter $C/clip_vision
ln -sfn $M/wai15 $C/diffusers/wai15
for n in lineart_anime tile; do ln -sf $M/cn_$n/diffusion_pytorch_model.fp16.safetensors $C/controlnet/noob_$n.safetensors; done
for f in $M/ipadapter/*.safetensors; do ln -sf $f $C/ipadapter/$(basename $f); done
ln -sf $M/clip_vision/sdxl_models/image_encoder/model.safetensors $C/clip_vision/clip_vision_bigG.safetensors
ls -la $C/ipadapter $C/controlnet $C/clip_vision
rm -rf $G/uvcache $G/pipcache
st "end; clean_G size $(du -sh $G | cut -f1); free $(df -h /root/art | tail -1 | awk '{print $4}')"
echo SETUP_G_DONE
