#!/bin/sh
B=/workspace/taylor/voice9/build_light; R=/workspace/taylor/voice9/inst/run9.sh
rm -f $B/res/screen_cache.json
sh $R help $B/pod/screen_light.py probe_f112p05 $B/takes/f112p05/vox_probe
sh $R help $B/pod/screen_light.py probe_f109p05 $B/takes/f109p05/vox_probe
echo SCR2-DONE
