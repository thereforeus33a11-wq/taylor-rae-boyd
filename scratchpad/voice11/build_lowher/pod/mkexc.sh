#!/bin/sh
# mkexc.sh NAME "cfg[:tag] cfg[:tag] ...": 3-line excerpt (lines 1, 5, 9, take 0) per screen point for the cheap Venice screen
# (24 kHz, -18 LUFS, 0.5 s gaps) into exc_NAME/, then a tar for download.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
N=$1; mkdir -p $B/exc_$N
for x in $2; do c=${x%%:*}; t=screen; case $x in *:*) t=${x##*:} ;; esac
  sh $R help $B/pod/mkmont.py $B/exc_$N/exc_${c}_$t.wav "$B/takes/$c/vox_$t/l*_t0.wav" 0.5 > /dev/null
done
cd $B && tar cf exc_$N.tar exc_$N && sha256sum exc_$N.tar > exc_$N.tar.sha256 && echo EXC-DONE $N
