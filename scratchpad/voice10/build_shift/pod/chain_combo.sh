#!/bin/sh
# chain_combo.sh: refs for the combined-cue levels, VoxCPM2 ultimate-clone screen (lines 1, 5, 9 x 2), montages, measurements.
R=/workspace/taylor/voice10/inst/run10.sh; B=/workspace/taylor/voice10/build_shift; cd /workspace/taylor/voice10
CF=p8f83r75a20,p7f83r75a20
sh $R help $B/pod/mkrefs_shift.py $CF all || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=$CF TAG=screen NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_shift.py || exit 1
SPEC=""
for c in $(echo $CF | tr ',' ' '); do
  sh $R help $B/pod/mkmont.py $B/mont/screen_$c.wav "$B/takes/$c/vox_screen/l*_t*.wav" 0.4 >/dev/null
  sh $R help $B/pod/mkmont.py $B/mont/excerpt_$c.wav "$B/takes/$c/vox_screen/l*_t0.wav" 0.5 >/dev/null
  SPEC="$SPEC;$c=$B/takes/$c/vox_screen/l*_t*.wav"
done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_shift.py comboscreen "${SPEC#;}" || exit 1
cd $B && tar cf $B/mont_combo.tar mont/screen_p*r75a20.wav mont/excerpt_p*r75a20.wav && echo CHAIN-COMBO-DONE
