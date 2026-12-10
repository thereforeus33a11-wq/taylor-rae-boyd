#!/bin/sh
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
sh $B/pod/gpuwait.sh || exit 1
SPEC=""
for c in raw f103p05 f105p05 f107p05 f109p05 f111p05 f112p05; do
  SPEC="$SPEC;${c}_U=$B/takes/$c/vox_probe/l*_t0.wav;${c}_C=$B/takes/$c/vox_probe/l*_t1.wav;${c}_UC=$B/takes/$c/vox_probe/l*_t*.wav"
done
for c in f103p05 f105p05 f107p05 f109p05 f111p05 f112p05; do SPEC="$SPEC;ref_${c}=$B/refs/$c/v9r_*.wav"; done
SPEC="$SPEC;ref_raw_all20=/workspace/taylor/voice9/data/refs/v9r_*.wav"
sh $R help $B/pod/sv_light.py probe "${SPEC#;}"
echo SV1-DONE
