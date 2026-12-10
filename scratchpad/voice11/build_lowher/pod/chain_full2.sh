#!/bin/sh
# chain_full2.sh: full builds (all 10 lines x 3 takes) of the screen winners.
#  C variants: speech engine 2 controllable clone (reference = her lowered husky ref + style note), then a light WORLD pass
#  on the output (post_world_lh.py: pitch, formant). N1 from the -5 st x0.89 refs, N2 from the -5 st x0.86 refs.
#  Split variant s5f86: continuation clone from the 'lite' refs (-2 st, x0.95), then WORLD -3 st x0.905 on the output.
# Then: measurements + distinctness on all takes, pick + pack per variant, distinctness on the picked 10.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
N1='a low, husky, slightly gravelly adult voice, relaxed Southern drawl'
N2='a low, husky, androgynous adult voice, relaxed Southern drawl'
sh $B/pod/gpuwait.sh || exit 1
MODE=C NOTE="$N1" CFGS=p5f89 TAG=fullC NTAKES=3 sh $R vox $B/pod/render_vox_lh.py || exit 1
MODE=C NOTE="$N2" CFGS=p5f86 TAG=fullC2 NTAKES=3 sh $R vox $B/pod/render_vox_lh.py || exit 1
CFGS=lite TAG=full NTAKES=3 sh $R vox $B/pod/render_vox_lh.py || exit 1
echo "render done $(date -u +%T)"
pq() { sh $R help $B/pod/post_world_lh.py $B/takes/$1/vox_$2 $3 -$4 $5 > /dev/null || exit 1; }
pq p5f89 fullC lhC_q3f97 3 0.97
pq p5f89 fullC lhC_q2f94 2 0.94
pq p5f89 fullC lhC_q3f94 3 0.94
pq p5f86 fullC2 lhC2_q2f97 2 0.97
pq p5f86 fullC2 lhC2_q3f97 3 0.97
pq lite full lh_s5f86 3 0.9053
echo "post done $(date -u +%T)"
PAIRS="lhC_q3f97:fullC lhC_q2f94:fullC lhC_q3f94:fullC lhC2_q2f97:fullC2 lhC2_q3f97:fullC2 lh_s5f86:full"
SPEC=""
for p in $PAIRS; do v=${p%%:*}; t=${p##*:}; SPEC="$SPEC;${v}_all=$B/takes/$v/vox_$t/l*_t*.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py full2 "${SPEC#;}" || exit 1
SPEC=""
for p in $PAIRS; do v=${p%%:*}; sh $R help $B/pod/pack_lh.py full2 ${v}_all $v || exit 1; SPEC="$SPEC;${v}_picked10=$B/picked/$v/l*_pick.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py picked2 "${SPEC#;}" || exit 1
echo CHAIN-FULL2-DONE $(date -u +%T)
