#!/bin/sh
# chain_cbx.sh CFGS: Chatterbox screen (lines 1, 5, 9 x 2 takes) from the shifted refs, montages, measurements.
R=/workspace/taylor/voice10/inst/run10.sh; B=/workspace/taylor/voice10/build_shift; cd /workspace/taylor/voice10
CF=$1
sh $B/pod/gpuwait.sh || exit 1
CFGS=$CF TAG=screen NTAKES=2 LINES=0,4,8 sh $R cbx $B/pod/render_cbx_shift.py || exit 1
SPEC=""
for c in $(echo $CF | tr ',' ' '); do
  sh $R help $B/pod/mkmont.py $B/mont/cbx_screen_$c.wav "$B/takes/$c/cbx_screen/l*_t*.wav" 0.4 >/dev/null
  SPEC="$SPEC;cbx_$c=$B/takes/$c/cbx_screen/l*_t*.wav"
done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_shift.py cbxscreen "${SPEC#;}" || exit 1
echo CHAIN-CBX-DONE
