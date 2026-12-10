#!/bin/bash
# Pod A "canon-paint" setup (CANON_PLAN §6.1, TOOLS §2.2): anime painting model + inpainting with line/depth/tile
# control + style adapter (SDXL Illustrious family), the second anime route (Anima + LLLite nets), the layer-split
# tool (See-through), the restorers (ONNX, uploaded) and mask models. Everything lives under /root/art (the pod's own
# persistent art disk; no network volume). Idempotent: re-running skips what is already there.
# Run on the pod:  nohup bash /root/art/setup/setup_A.sh > /root/art/logs/setup_A.log 2>&1 &
set -u
ART=/root/art
export HF_HOME=$ART/hf HF_XET_HIGH_PERFORMANCE=1 PIP_CACHE_DIR=$ART/pipcache UV_CACHE_DIR=$ART/uvcache
mkdir -p $ART/logs $ART/models $ART/smoke $ART/jobs/queue $ART/jobs/running $ART/jobs/done $ART/out
T0=$(date +%s)
st() { echo "$(date -u +%FT%TZ) +$(( $(date +%s) - T0 ))s STEP $*"; }
ok() { echo "$(date -u +%FT%TZ) +$(( $(date +%s) - T0 ))s $1 $2"; }
V=$ART/venv; PY=$V/bin/python
F="$PY $ART/setup/fetch.py"
M=$ART/models
st "begin setup_A on $(hostname); disk: $(df -h $ART | tail -1 | awk '{print $4}') free on art disk"

# 1. Python env on the art disk; torch comes from the image (system site packages), so it is not re-downloaded.
st venv
[ -x $PY ] || python -m venv --system-site-packages $V
uv pip install --python $PY -q -U "huggingface_hub[hf_xet]" "diffusers>=0.36" "transformers>=4.56,<5" accelerate safetensors \
  peft opencv-python-headless scikit-image pillow numpy scipy onnxruntime-gpu psd-tools einops omegaconf \
  && ok OK venv || ok FAIL venv
# The installs above can pull a newer torch into the venv than the image's; keep torchvision matched to it.
uv pip install --python $PY -q torchvision && ok OK "torch $($PY -c 'import torch,torchvision;print(torch.__version__,torchvision.__version__)')" || ok FAIL torchvision

# 2. The anime painting model first, then the first image (timed from a fresh disk).
st "fetch anime painting model"
$F John6666/wai-nsfw-illustrious-sdxl-v150-sdxl $M/wai15 '*.json' '*.txt' 'text_encoder/*' 'text_encoder_2/*' 'tokenizer/*' 'tokenizer_2/*' 'unet/*' 'vae/*' 'scheduler/*'
st "first image"
$PY $ART/setup/first_A.py && ok OK first_image || ok FAIL first_image

# 3. Control nets (fp16 single files + config), inpaint net, union net, style adapter and its image encoders.
st "fetch control nets"
for n in lineart_anime depth tile; do
  $F Eugeoter/noob-sdxl-controlnet-$n $M/controlnet/noob_$n 'config.json' 'diffusion_pytorch_model.fp16.safetensors'
done
$F xinsir/controlnet-union-sdxl-1.0 $M/controlnet/union_promax 'config_promax.json' 'config.json' 'diffusion_pytorch_model_promax.safetensors'
$F Wenaka/NoobAI_XL_Inpainting_ControlNet_Full $M/controlnet/noob_inpaint '*.safetensors' '*.json' '*.md'
st "fetch style adapter"
$F subby2006/noob-ipa $M/ipadapter '*.safetensors'
$F h94/IP-Adapter $M/clip_vision 'sdxl_models/image_encoder/model.safetensors' 'sdxl_models/image_encoder/config.json' 'models/image_encoder/model.safetensors' 'models/image_encoder/config.json'

# 4. Second anime route: Anima base 1.0 + its text encoder + VAE + LLLite nets (inpaint, pose, any-test).
st "fetch second anime route"
$F circlestone-labs/Anima $M/anima 'split_files/diffusion_models/anima-base-v1.0.safetensors' 'split_files/text_encoders/qwen_3_06b_base.safetensors' 'split_files/vae/qwen_image_vae.safetensors'
$F kawaimasa/Anima_Kawai_Inpaint_ControlNet-LLLite $M/lllite/kawai '*.safetensors'
$F kohya-ss/Anima-LLLite $M/lllite/kohya 'anima-lllite-inpainting-v2.safetensors' 'anima-lllite-any-test-like-v2.safetensors' 'anima-lllite-pose-1.safetensors'
$F toyxyz/Anima_ControlNet-LLLite $M/lllite/toyxyz 'anima_3dpose_6200.safetensors' 'anima_3dpose_outline_7000.safetensors'
# LAXMAYDAY/Anima_Tile_and_Repair_ControlNet-LLLite is gated (manual approval): not fetched; logged here.
ok SKIP "LAXMAYDAY tile/repair LLLite (gated: manual approval needed)"

# 5. Mask models (small).
st "fetch mask models"
$F ZhengPeng7/BiRefNet $M/birefnet '*.safetensors' '*.json' '*.py' '*.txt'
$F skytnt/anime-seg $M/anime_seg 'isnetis.onnx'
$F Comfy-Org/sam3.1 $M/sam3 'checkpoints/sam3.1_multiplex_fp16.safetensors'

# 6. ComfyUI headless + the nodes the routes need (control nets, style adapter, Anima LLLite). Models are linked in.
st "ComfyUI"
cd $ART
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI && uv pip install --python $PY -q -r requirements.txt && ok OK comfy_reqs || ok FAIL comfy_reqs
cd custom_nodes
for r in Kosinkadink/ComfyUI-Advanced-ControlNet cubiq/ComfyUI_IPAdapter_plus kohya-ss/ComfyUI-Anima-LLLite; do
  d=$(basename $r); [ -d $d ] || git clone -q --depth 1 https://github.com/$r.git && ok OK "node $r" || ok FAIL "node $r"
  [ -f $d/requirements.txt ] && uv pip install --python $PY -q -r $d/requirements.txt
done
C=$ART/ComfyUI/models
mkdir -p $C/diffusers $C/controlnet $C/ipadapter $C/clip_vision $C/diffusion_models $C/text_encoders $C/vae
ln -sfn $M/wai15 $C/diffusers/wai15
for n in lineart_anime depth tile; do ln -sf $M/controlnet/noob_$n/diffusion_pytorch_model.fp16.safetensors $C/controlnet/noob_$n.safetensors; done
ln -sf $M/controlnet/union_promax/diffusion_pytorch_model_promax.safetensors $C/controlnet/union_promax.safetensors
ln -sf $M/controlnet/noob_inpaint/NoobAI_Inpainting_ControlNet.safetensors $C/controlnet/noob_inpaint.safetensors
for f in $M/lllite/*/*.safetensors; do ln -sf $f $C/controlnet/$(basename $f); done
ln -sf $M/ipadapter/noobIPAMARK1_mark1.safetensors $C/ipadapter/noobIPAMARK1_mark1.safetensors
ln -sf $M/clip_vision/sdxl_models/image_encoder/model.safetensors $C/clip_vision/clip_vision_bigG.safetensors
ln -sf $M/clip_vision/models/image_encoder/model.safetensors $C/clip_vision/clip_vision_h.safetensors
ln -sf $M/anima/split_files/diffusion_models/anima-base-v1.0.safetensors $C/diffusion_models/
ln -sf $M/anima/split_files/text_encoders/qwen_3_06b_base.safetensors $C/text_encoders/
ln -sf $M/anima/split_files/vae/qwen_image_vae.safetensors $C/vae/
st "ComfyUI start check"
cd $ART/ComfyUI && (timeout 240 $PY main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch > $ART/logs/comfy_check.log 2>&1 &)
for i in $(seq 1 46); do sleep 5; curl -s 127.0.0.1:8188/system_stats >/dev/null && break; done
if curl -s 127.0.0.1:8188/object_info > $ART/logs/comfy_object_info.json; then
  $PY - <<'EOF'
import json
o = json.load(open('/root/art/logs/comfy_object_info.json'))
want = ['DiffusersLoader', 'ControlNetLoader', 'ACN_AdvancedControlNetApply', 'IPAdapterAdvanced', 'IPAdapterModelLoader']
ll = [k for k in o if 'lllite' in k.lower()]
print('COMFY nodes', len(o), {w: (w in o) for w in want}, 'lllite nodes:', ll[:6])
EOF
  ok OK comfy_start
else ok FAIL comfy_start; fi
pkill -f "main.py --listen 127.0.0.1 --port 8188" 2>/dev/null

# 7. Layer-split tool (See-through): code + its three weight repos into the HF cache, where its code looks.
st "layer-split tool"
cd $ART
[ -d see-through ] || git clone -q --depth 1 https://github.com/shitagaki-lab/see-through.git && ok OK "clone see-through" || ok FAIL "clone see-through"
# See-through pins its own stack (transformers 5.0, diffusers 0.37, torch 2.8 = the image's), so it gets its own venv.
VS=$ART/venv_st
if [ -f see-through/requirements.txt ]; then
  [ -x $VS/bin/python ] || python -m venv --system-site-packages $VS
  # pip (not uv) sees the image's torch 2.8.0 through the system site packages, so torch is not downloaded again.
  (cd see-through && $VS/bin/pip install -q --no-cache-dir -r requirements.txt && ln -sfn common/assets assets) \
     && ok OK st_reqs || ok FAIL st_reqs
  $VS/bin/python -c "import torch, diffusers, transformers; print('ST env', torch.__version__, diffusers.__version__, transformers.__version__, torch.cuda.is_available())"
fi
$F layerdifforg/seethroughv0.0.2_layerdiff3d -cache
$F layerdifforg/seethroughv0.0.1_marigold -cache
$F 24yearsold/l2d_sam_iter2 -cache

# 8. Restorers: uploaded from the clean master's models (podio) to $M/restore before this step; check they load.
st "restorers"
$PY - <<'EOF'
import glob, onnxruntime as ort
fs = sorted(glob.glob('/root/art/models/restore/*.onnx'))
for f in fs:
    try:
        s = ort.InferenceSession(f, providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])
        print('RESTORE OK', f.split('/')[-1], s.get_providers()[0])
    except Exception as e:
        print('RESTORE FAIL', f, str(e)[:120])
print('RESTORE count', len(fs))
EOF

rm -rf $ART/uvcache $ART/pipcache  # the venvs live on the art disk; the caches are not needed again
st "end setup_A; art disk used $(du -sh $ART 2>/dev/null | cut -f1); free $(df -h $ART | tail -1 | awk '{print $4}')"
echo "SETUP_A_DONE $(date -u +%FT%TZ) total $(( $(date +%s) - T0 ))s"
