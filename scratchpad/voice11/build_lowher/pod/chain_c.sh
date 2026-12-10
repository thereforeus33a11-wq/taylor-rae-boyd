#!/bin/sh
# chain_c.sh: speech engine 2's own setting for texture: controllable clone (reference = her lowered husky ref + a style
# note, no prompt continuation) at more points, a second note wording, and a light WORLD pass on the output (q<st>f<fm> =
# pitch -st semitones, formants x fm/100) to bring its pitch into 140-160 Hz. Screen lines 1, 5, 9 x 2 takes; meter montages; measurements.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
N1='a low, husky, slightly gravelly adult voice, relaxed Southern drawl'
N2='a low, husky, androgynous adult voice, relaxed Southern drawl'
sh $B/pod/gpuwait.sh || exit 1
MODE=C NOTE="$N1" CFGS=p5f86,p6f86,p6f89 TAG=screenC NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_lh.py || exit 1
sh $B/pod/gpuwait.sh || exit 1
MODE=C NOTE="$N2" CFGS=p5f89,p5f86 TAG=screenC2 NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_lh.py || exit 1
echo "render done $(date -u +%T)"
pq() { sh $R help $B/pod/post_world_lh.py $B/takes/$1/vox_$2 $3 -$4 $5 > /dev/null || exit 1; }
pq p5f89 screenC Cq_p5f89_q2f97 2 0.97
pq p5f89 screenC Cq_p5f89_q2f94 2 0.94
pq p5f89 screenC Cq_p5f89_q3f97 3 0.97
pq p5f86 screenC Cq_p5f86_q2f97 2 0.97
pq p5f86 screenC2 Cq2_p5f86_q2f97 2 0.97
echo "post done $(date -u +%T)"
mkdir -p $B/mont3; SPEC=""
for x in p5f86:screenC p6f86:screenC p6f89:screenC p5f89:screenC2 p5f86:screenC2 Cq_p5f89_q2f97:screenC Cq_p5f89_q2f94:screenC Cq_p5f89_q3f97:screenC Cq_p5f86_q2f97:screenC Cq2_p5f86_q2f97:screenC2; do
  c=${x%%:*}; t=${x##*:}; n=${c}_$t
  sh $R help $B/pod/mkmeter.py $B/mont3/screen_$n.flac "$B/takes/$c/vox_$t/l*_t*.wav" 0.4 >/dev/null
  SPEC="$SPEC;$n=$B/takes/$c/vox_$t/l*_t*.wav"
done
cd $B && tar cf $B/mont_c.tar mont3 && sha256sum $B/mont_c.tar > $B/mont_c.tar.sha256
cd /workspace/taylor/voice11
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py cmode "${SPEC#;}" || exit 1
echo CHAIN-C-DONE $(date -u +%T)
