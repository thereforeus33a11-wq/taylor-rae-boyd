#!/bin/sh
B=/workspace/taylor/voice9/build_light
cd /workspace/taylor/voice9 && sh build_light/pod/gpuwait.sh && sh inst/run9.sh help build_light/pod/sv_light.py youthpick "light_d87_C_picked10y=$B/picked/light_d87_C/l*_pick.wav;light_d85_U_picked10y=$B/picked/light_d85_U/l*_pick.wav"
echo SVY-DONE
