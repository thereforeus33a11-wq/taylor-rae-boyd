#!/bin/bash
# Build rig_him-shaped trees in /dev/shm and run the rig's own tools (copies in _work/rig_tools) on them.
#   tree OLD: rig_him's current body.png      -> must reproduce rig_him's current outputs byte for byte
#   tree NEW: fly_closed/rig/body/body.png    -> the staged outputs
# usage: build_trees.sh <scratchpad> <shm root>
set -euo pipefail
S=$1; T=$2; RT=$S/fly_closed/rig/_work/rig_tools; RH=$S/rig_him
mkdir -p "$T"
for tag in old new; do
  D=$T/rh_$tag
  mkdir -p $D/body $D/repair/work $D/preview $D/icons $D/work_rig
  if [ $tag = old ]; then ln -sf $RH/body/body.png $D/body/body.png; else ln -sf $S/fly_closed/rig/body/body.png $D/body/body.png; fi
  ln -sf $RH/body/regions.json $D/body/regions.json
  ln -sf $RH/work_rig/overlay_alpha $D/work_rig/overlay_alpha
  ln -sf $RH/work_rig/hair_front_mask_headcrop.png $D/work_rig/hair_front_mask_headcrop.png
  cp -r $RH/rig $D/rig            # post_rig_him.py writes into the rig dir: run it on a copy
  python3 -I $RT/body_masks.py $D/body/body.png $D/body > $T/masks_$tag.log
  python3 -I $RT/flatten_bg_him.py $D > $T/flatten_$tag.log
  python3 -I $RT/post_rig_him.py $D $D/rig > $T/post_$tag.log
  python3 -I $RT/icons_him.py $D > $T/icons_$tag.log
done
echo done
