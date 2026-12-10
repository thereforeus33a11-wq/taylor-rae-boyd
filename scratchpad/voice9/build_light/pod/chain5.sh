#!/bin/sh
# chain5: formants down x0.87, x0.85 with pitch +1 st
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
C4="d87p10 d85p10"
sh $R help $B/pod/mkrefs_light.py d87p10,d85p10 || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=d87p10,d85p10 TAG=probe MODES=U,C,U,C sh $R vox $B/pod/render_vox_light.py || exit 1
for c in $C4; do
  sh $R help $B/pod/mkmont.py $B/mont/${c}_U.wav "$B/takes/$c/vox_probe/l*_t0.wav"
  sh $R help $B/pod/mkmont.py $B/mont/${c}_C.wav "$B/takes/$c/vox_probe/l*_t1.wav"
done
sh $B/pod/gpuwait.sh || exit 1
SPEC=""
for c in $C4; do
  SPEC="$SPEC;${c}_U2=$B/takes/$c/vox_probe/l*_t[02].wav;${c}_C2=$B/takes/$c/vox_probe/l*_t[13].wav;${c}_UC4=$B/takes/$c/vox_probe/l*_t*.wav;ref_${c}=$B/refs/$c/v9r_*.wav"
done
sh $R help $B/pod/sv_light.py probe5 "${SPEC#;}"
echo CHAIN5-DONE
