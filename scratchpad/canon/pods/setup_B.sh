#!/bin/bash
# Pod B "canon-views" setup (CANON_PLAN §6.1, TOOLS §2.2): the masked-edit model (Qwen-Image-2.1) with its new-angle
# adapter (AnyAngle) and the anime adapter, headless Blender with the open MakeHuman base mesh (CC0) for the proxy
# body, then the draft-angle route (edit-2511 FP8 + angles adapter) and the 3D-from-picture tool (TRELLIS.2) as optional
# extras. Everything under /root/art (the pod's own persistent art disk; no network volume). Idempotent.
# Run on the pod:  nohup bash /root/art/setup/setup_B.sh > /root/art/logs/setup_B.log 2>&1 &
set -u
ART=/root/art
export HF_HOME=$ART/hf HF_XET_HIGH_PERFORMANCE=1 PIP_CACHE_DIR=$ART/pipcache UV_CACHE_DIR=$ART/uvcache
mkdir -p $ART/logs $ART/models $ART/smoke $ART/jobs/queue $ART/jobs/running $ART/jobs/done $ART/out $ART/proxy
T0=$(date +%s)
st() { echo "$(date -u +%FT%TZ) +$(( $(date +%s) - T0 ))s STEP $*"; }
ok() { echo "$(date -u +%FT%TZ) +$(( $(date +%s) - T0 ))s $1 $2"; }
V=$ART/venv; PY=$V/bin/python
F="$PY $ART/setup/fetch.py"
M=$ART/models
st "begin setup_B on $(hostname); art disk free $(df -h $ART | tail -1 | awk '{print $4}')"

# 1. Python env (torch from the image). The masked-edit model needs diffusers from source and a new transformers.
st venv
[ -x $PY ] || python -m venv --system-site-packages $V
uv pip install --python $PY -q -U "huggingface_hub[hf_xet]" "transformers>=5.17" accelerate safetensors peft \
  "git+https://github.com/huggingface/diffusers" opencv-python-headless pillow numpy scipy trimesh \
  && ok OK venv || ok FAIL venv
# The installs above can pull a newer torch into the venv than the image's; keep torchvision matched to it.
uv pip install --python $PY -q torchvision && ok OK "torch $($PY -c 'import torch,torchvision;print(torch.__version__,torchvision.__version__)')" || ok FAIL torchvision

# 2. Masked-edit model, then its first image (timed from a fresh disk).
st "fetch masked-edit model"
$F Qwen/Qwen-Image-2.1 $M/qwen21
st "first image"
$PY $ART/setup/first_B.py && ok OK first_image || ok FAIL first_image

# 3. Its adapters: new angle (AnyAngle) and the anime style (V3 original, the card's recommended one).
st "fetch adapters"
$F lilylilith/QI_2.1_AnyAngle $M/lora '*.safetensors'
$F MicksHF/Qwen-Image-2.1-Anime-Fusal $M/lora 'loras/fusal-qwen-image-2.1-v3-exact-r80.safetensors'

# 4. Headless Blender (official tarball) + the open base mesh for the proxy body.
st "Blender"
apt-get -qq update >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get -qq install -y libxrender1 libxi6 libxkbcommon0 \
  libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrandr2 libxinerama1 libxcursor1 xz-utils >/dev/null 2>&1
cd $ART
if [ ! -x $ART/blender/blender ]; then
  for v in 4.5/blender-4.5.3 4.5/blender-4.5.2 4.2/blender-4.2.9; do
    u="https://download.blender.org/release/Blender${v%%/*}/${v##*/}-linux-x64.tar.xz"
    curl -sfL "$u" -o blender.tar.xz && tar -xf blender.tar.xz && mv ${v##*/}-linux-x64 blender && rm -f blender.tar.xz && break
  done
fi
[ -x $ART/blender/blender ] && ok OK "blender $($ART/blender/blender --version 2>/dev/null | head -1)" || ok FAIL blender
st "base mesh"
if [ ! -f $ART/proxy/base.obj ]; then
  [ -d mpfb2 ] || git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2.git
  B=$(find mpfb2 -name base.obj 2>/dev/null | head -1)
  if [ -z "$B" ]; then
    curl -sfL http://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip -o mh_sys.zip \
      && mkdir -p mh_sys && (cd mh_sys && unzip -q -o ../mh_sys.zip) && B=$(find mh_sys -name base.obj | head -1)
  fi
  if [ -z "$B" ]; then
    [ -d makehuman ] || git clone -q --depth 1 https://github.com/makehumancommunity/makehuman.git
    B=$(find makehuman -name base.obj 2>/dev/null | head -1)
  fi
  [ -n "$B" ] && cp "$B" $ART/proxy/base.obj
fi
[ -f $ART/proxy/base.obj ] && ok OK "base mesh $(grep -c '^v ' $ART/proxy/base.obj) verts" || ok FAIL "base mesh"
st "first proxy render"
$ART/blender/blender -b --factory-startup -noaudio --python $ART/setup/first_blender.py > $ART/logs/first_blender.log 2>&1
grep -E "FIRST_BLENDER|Error|error" $ART/logs/first_blender.log | tail -5
[ -f $ART/smoke/first_proxy.png ] && ok OK first_proxy_render || ok FAIL first_proxy_render

# 5. Optional extras (TOOLS §2.2): the draft-angle route and the 3D-from-picture tool. Failures here do not block.
st "fetch draft-angle route (optional)"
$F 1038lab/Qwen-Image-Edit-2511-FP8 $M/edit2511_fp8 '*.json' '*.txt' '*.safetensors' '*.model' 'tokenizer/*' 'processor/*'
$F fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA $M/lora '*.safetensors'
# the FP8 file is the transformer only: its text encoder, VAE, tokenizer and configs come from the official repo
$F Qwen/Qwen-Image-Edit-2511 $M/edit2511 'model_index.json' 'text_encoder/*' 'vae/*' 'tokenizer/*' 'processor/*' 'scheduler/*' 'transformer/config.json'
st "3D-from-picture tool (optional)"
$F microsoft/TRELLIS.2-4B $M/trellis2
cd $ART; [ -d TRELLIS.2 ] || git clone -q --depth 1 https://github.com/microsoft/TRELLIS.2.git && ok OK "clone TRELLIS.2" || ok FAIL "clone TRELLIS.2"
ok NOTE "TRELLIS.2 CUDA extensions are not built here (long compile); built on first use if the pilot needs it"

st "end setup_B; art disk used $(du -sh $ART 2>/dev/null | cut -f1); free $(df -h $ART | tail -1 | awk '{print $4}')"
echo "SETUP_B_DONE $(date -u +%FT%TZ) total $(( $(date +%s) - T0 ))s"
