#!/bin/sh
# chain_full.sh "CFG:VID CFG:VID ..." [POST_ST POST_FM POST_VID]: 3 full takes of all 10 lines per grid point (one VoxCPM2
# load), plus (optional) the "post" variant: 3 full takes from the lightly shifted refs ('lite'), then WORLD on the output.
# Arg 5 = run tag for the result names (res/eval_full<tag>.json, eval_picked<tag>.json).
# Then per variant: measurements + distinctness on all takes, pick + pack, distinctness on the picked 10.
R=/workspace/taylor/voice10/inst/run10.sh; B=/workspace/taylor/voice10/build_shift; cd /workspace/taylor/voice10
PAIRS=$1; PST=$2; PFM=$3; PVID=$4; EV=${5:-1}
CFGS=$(for p in $PAIRS; do echo ${p%%:*}; done | tr '\n' ',' | sed 's/,$//')
[ -n "$PVID" ] && CFGS="$CFGS,lite"
sh $B/pod/gpuwait.sh || exit 1
CFGS=$CFGS TAG=full NTAKES=3 sh $R vox $B/pod/render_vox_shift.py || exit 1
if [ -n "$PVID" ]; then
  sh $R help $B/pod/post_world.py $B/takes/lite/vox_full post_$PVID $PST $PFM || exit 1
  PAIRS="$PAIRS post_$PVID:$PVID"
fi
SPEC=""
for p in $PAIRS; do c=${p%%:*}; v=${p##*:}; SPEC="$SPEC;${v}_all=$B/takes/$c/vox_full/l*_t*.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_shift.py full$EV "${SPEC#;}" || exit 1
SPEC=""
for p in $PAIRS; do v=${p##*:}; sh $R help $B/pod/pack_shift.py full$EV ${v}_all $v || exit 1; SPEC="$SPEC;${v}_picked10=$B/picked/$v/l*_pick.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_shift.py picked$EV "${SPEC#;}" || exit 1
echo CHAIN-FULL-DONE
