#!/bin/sh
# chain_voxC.sh: VoxCPM2 controllable clone from the shifted refs with a style note (diagnostic screen), montages, measurements.
R=/workspace/taylor/voice10/inst/run10.sh; B=/workspace/taylor/voice10/build_shift; cd /workspace/taylor/voice10
CF=$1
sh $B/pod/gpuwait.sh || exit 1
MODE=C NOTE='a young man in his early twenties, soft light tenor voice, relaxed Southern drawl' CFGS=$CF TAG=screenC NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_shift.py || exit 1
SPEC=''
for c in $(echo $CF | tr ',' ' '); do
  sh $R help $B/pod/mkmont.py $B/mont/voxC_screen_$c.wav "$B/takes/$c/vox_screenC/l*_t*.wav" 0.4 >/dev/null
  SPEC="$SPEC;voxC_$c=$B/takes/$c/vox_screenC/l*_t*.wav"
done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_shift.py voxCscreen "${SPEC#;}" || exit 1
cd $B && tar cf $B/mont_alt.tar mont/cbx_screen_* mont/voxC_screen_* && echo CHAIN-VOXC-DONE
