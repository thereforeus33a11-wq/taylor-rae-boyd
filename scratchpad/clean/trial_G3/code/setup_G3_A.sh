#!/bin/bash
# Trial G3 setup on canon pod A (pod B could not start: its host had no free GPU from 08:06 on).
# Pod A already holds every weight G needs (the same painting model, line-art and tile control nets, style adapter
# and its image encoder, the same files trial G fetched onto B) and a working ComfyUI venv, but its art disk has
# no room for a second 28 GB copy. So, all under /root/art/clean_G and nothing installed or downloaded:
#  - a copy of A's ComfyUI code (no models, inputs or outputs; only the style-adapter custom nodes);
#  - model folders that only hold symlinks to A's existing weight files (read only);
#  - venv -> A's existing venv (used read only).
set -eu
G=/root/art/clean_G; A=/root/art
mkdir -p $G/logs $G/in_G3 $G/out_G3 $G/ComfyUI
if [ ! -f $G/ComfyUI/main.py ]; then
  tar -C $A/ComfyUI --exclude=./models --exclude=./input --exclude=./output --exclude=./user --exclude=./temp \
      --exclude=./custom_nodes/ComfyUI-Anima-LLLite --exclude=./custom_nodes/ComfyUI-Advanced-ControlNet \
      --exclude='*/__pycache__' -cf - . | tar -C $G/ComfyUI -xf -
fi
M=$G/ComfyUI/models; mkdir -p $M/diffusers $M/controlnet $M/ipadapter $M/clip_vision $G/ComfyUI/input $G/ComfyUI/output
ln -sfn $A/models/wai15 $M/diffusers/wai15
for n in lineart_anime tile; do ln -sf $A/models/controlnet/noob_$n/diffusion_pytorch_model.fp16.safetensors $M/controlnet/noob_$n.safetensors; done
ln -sf $A/models/ipadapter/noobIPAMARK1_mark1.safetensors $M/ipadapter/noobIPAMARK1_mark1.safetensors
ln -sf $A/models/clip_vision/sdxl_models/image_encoder/model.safetensors $M/clip_vision/clip_vision_bigG.safetensors
[ -e $G/venv ] || ln -s $A/venv $G/venv
ls -la $M/diffusers $M/controlnet $M/ipadapter $M/clip_vision; du -sh $G; df -h $A | tail -1
echo SETUP_G3_A_DONE
