#!/bin/sh
# chain4: formants down (x0.95, 0.92, 0.89) with pitch +1 st; 2 U + 2 C probe takes per line; SV; montages
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
C4="d95p10 d92p10 d89p10"
sh $R help $B/pod/mkrefs_light.py d95p10,d92p10,d89p10 || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=d95p10,d92p10,d89p10 TAG=probe MODES=U,C,U,C sh $R vox $B/pod/render_vox_light.py || exit 1
for c in $C4; do
  sh $R help $B/pod/mkmont.py $B/mont/${c}_U.wav "$B/takes/$c/vox_probe/l*_t0.wav"
  sh $R help $B/pod/mkmont.py $B/mont/${c}_C.wav "$B/takes/$c/vox_probe/l*_t1.wav"
done
sh $B/pod/gpuwait.sh || exit 1
SPEC=""
for c in $C4; do
  SPEC="$SPEC;${c}_U2=$B/takes/$c/vox_probe/l*_t[02].wav;${c}_C2=$B/takes/$c/vox_probe/l*_t[13].wav;${c}_UC4=$B/takes/$c/vox_probe/l*_t*.wav;ref_${c}=$B/refs/$c/v9r_*.wav"
done
sh $R help $B/pod/sv_light.py probe4 "${SPEC#;}"
echo CHAIN4-DONE
