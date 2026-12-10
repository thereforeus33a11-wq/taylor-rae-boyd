#!/bin/sh
# chain2: pitch +1 st at the top formant levels; 2 takes per mode at the top levels; distinctness per mode
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
sh $R help $B/pod/mkrefs_light.py f111p10,f112p10 || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=f111p05,f112p05,f111p10,f112p10 TAG=probe MODES=U,C,U,C sh $R vox $B/pod/render_vox_light.py || exit 1
sh $B/pod/gpuwait.sh || exit 1
SPEC=""
for c in f111p05 f112p05 f111p10 f112p10; do
  SPEC="$SPEC;${c}_U2=$B/takes/$c/vox_probe/l*_t[02].wav;${c}_C2=$B/takes/$c/vox_probe/l*_t[13].wav;${c}_UC4=$B/takes/$c/vox_probe/l*_t*.wav"
done
for c in f111p10 f112p10; do SPEC="$SPEC;ref_${c}=$B/refs/$c/v9r_*.wav"; done
sh $R help $B/pod/sv_light.py probe2 "${SPEC#;}"
echo CHAIN2-DONE
