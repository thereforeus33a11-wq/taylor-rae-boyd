#!/bin/sh
B=/workspace/taylor/voice9/build_light; R=/workspace/taylor/voice9/inst/run9.sh; mkdir -p $B/mont
for c in ${CFGS:-raw f109p05 f112p05}; do
  sh $R help $B/pod/mkmont.py $B/mont/${c}_U.wav "$B/takes/$c/vox_probe/l*_t0.wav"
  sh $R help $B/pod/mkmont.py $B/mont/${c}_C.wav "$B/takes/$c/vox_probe/l*_t1.wav"
done
echo MONT-DONE
