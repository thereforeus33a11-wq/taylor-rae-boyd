#!/bin/sh
# chain1: light refs -> VoxCPM2 probe renders (1 U + 1 C take per line per level) -> distinctness of probes and refs
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
sh $R help $B/pod/mkrefs_light.py || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=raw,f103p05,f105p05,f107p05,f109p05,f111p05,f112p05 TAG=probe MODES=U,C sh $R vox $B/pod/render_vox_light.py || exit 1
sh $B/pod/gpuwait.sh || exit 1
SPEC=""
for c in raw f103p05 f105p05 f107p05 f109p05 f111p05 f112p05; do
  SPEC="$SPEC;${c}_U=$B/takes/$c/vox_probe/l*_t0.wav;${c}_C=$B/takes/$c/vox_probe/l*_t1.wav;${c}_UC=$B/takes/$c/vox_probe/l*_t*.wav"
done
for c in f103p05 f105p05 f107p05 f109p05 f111p05 f112p05; do SPEC="$SPEC;ref_${c}=$B/refs/$c/v9r_*.wav"; done
SPEC="$SPEC;ref_raw=/workspace/taylor/voice9/data/refs/v9r_0[0-5]*.wav"
sh $R help $B/pod/sv_light.py probe "${SPEC#;}"
echo CHAIN1-DONE
