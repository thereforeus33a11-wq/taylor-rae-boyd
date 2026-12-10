#!/bin/sh
# chain3 (diagnostic): WORLD resynthesis only / pitch only, and Praat formant change, to find why the meter hears a child
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
C3="w100p00 w100p05 pr107p05 pr112p05"
sh $R help $B/pod/mkrefs_light.py w100p00,w100p05,pr107p05,pr112p05 || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=w100p00,w100p05,pr107p05,pr112p05 TAG=probe MODES=U,C sh $R vox $B/pod/render_vox_light.py || exit 1
for c in $C3; do
  sh $R help $B/pod/mkmont.py $B/mont/${c}_U.wav "$B/takes/$c/vox_probe/l*_t0.wav"
  sh $R help $B/pod/mkmont.py $B/mont/${c}_C.wav "$B/takes/$c/vox_probe/l*_t1.wav"
done
for c in f103p05 f112p05 w100p00 pr107p05 pr112p05; do sh $R help $B/pod/mkmont.py $B/mont/ref_${c}.wav "$B/refs/$c/v9r_*.wav"; done
sh $R help $B/pod/mkmont.py $B/mont/ref_raw.wav "/workspace/taylor/voice9/data/refs/v9r_0[0-4]*.wav"
sh $B/pod/gpuwait.sh || exit 1
SPEC=""
for c in $C3; do
  SPEC="$SPEC;${c}_U=$B/takes/$c/vox_probe/l*_t0.wav;${c}_C=$B/takes/$c/vox_probe/l*_t1.wav;${c}_UC=$B/takes/$c/vox_probe/l*_t*.wav"
done
for c in pr107p05 pr112p05; do SPEC="$SPEC;ref_${c}=$B/refs/$c/v9r_*.wav"; done
sh $R help $B/pod/sv_light.py probe3 "${SPEC#;}"
echo CHAIN3-DONE
