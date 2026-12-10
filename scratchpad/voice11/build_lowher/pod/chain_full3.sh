#!/bin/sh
# chain_full3.sh: two more controllable-clone builds (her -5 st x0.89 husky refs as the voice reference) with style notes
# that lean the delivery away from her melody (N3: a gravelly man's delivery; N4: deep, husky), then the same light WORLD
# pass as lhC_q3f97 (-3 st, x0.97). All 10 lines x 3 takes; measurements, pick + pack, distinctness, meter.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
N3='a husky, gravelly-voiced man in his thirties, low and relaxed, Southern drawl'
N4='a deep, husky, gravelly adult voice, relaxed Southern drawl'
sh $B/pod/gpuwait.sh || exit 1
MODE=C NOTE="$N3" CFGS=p5f89 TAG=fullC3 NTAKES=3 sh $R vox $B/pod/render_vox_lh.py || exit 1
MODE=C NOTE="$N4" CFGS=p5f89 TAG=fullC4 NTAKES=3 sh $R vox $B/pod/render_vox_lh.py || exit 1
echo "render done $(date -u +%T)"
sh $R help $B/pod/post_world_lh.py $B/takes/p5f89/vox_fullC3 lhC3_q3f97 -3 0.97 > /dev/null || exit 1
sh $R help $B/pod/post_world_lh.py $B/takes/p5f89/vox_fullC4 lhC4_q3f97 -3 0.97 > /dev/null || exit 1
PAIRS="lhC3_q3f97:fullC3 lhC4_q3f97:fullC4"
SPEC=""
for p in $PAIRS; do v=${p%%:*}; t=${p##*:}; SPEC="$SPEC;${v}_all=$B/takes/$v/vox_$t/l*_t*.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py full3 "${SPEC#;}" || exit 1
SPEC=""; F=""
for p in $PAIRS; do v=${p%%:*}; sh $R help $B/pod/pack_lh.py full3 ${v}_all $v || exit 1; SPEC="$SPEC;${v}_picked10=$B/picked/$v/l*_pick.wav"; F="$F $(ls -d $B/pack/$v/l*.wav $B/pack/$v/montage_all10.wav)"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py picked3 "${SPEC#;}" || exit 1
sh $B/pod/meter_pod.sh $B/res/meter_full3.jsonl $F
echo CHAIN-FULL3-DONE $(date -u +%T)
