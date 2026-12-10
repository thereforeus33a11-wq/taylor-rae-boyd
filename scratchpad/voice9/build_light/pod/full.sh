#!/bin/sh
# full.sh CFG MODES VID: render 3 full takes per line, screen + pack the best take per line, distinctness on the takes
# (all takes and the 10 picked ones). Usage: sh full.sh f112p05 C,C,C light_f112_C
CFG=$1; MODES=$2; VID=$3
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
sh $B/pod/gpuwait.sh || exit 1
CFGS=$CFG TAG=full MODES=$MODES sh $R vox $B/pod/render_vox_light.py || exit 1
sh $B/pod/gpuwait.sh || exit 1
PACK=1 sh $R help $B/pod/screen_light.py $VID $B/takes/$CFG/vox_full || exit 1
mkdir -p $B/picked/$VID; rm -f $B/picked/$VID/*.wav
sh $R help -c "import json,shutil; d=json.load(open('$B/res/screen_$VID.json'));[shutil.copy(b['file'], '$B/picked/$VID/l%d_pick.wav' % int(i)) for i,b in d['best'].items()]"
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/sv_light.py $VID "${VID}_all=$B/takes/$CFG/vox_full/l*_t*.wav;${VID}_picked10=$B/picked/$VID/l*_pick.wav"
cd $B/pack && tar cf $B/pack_$VID.tar $VID && sha256sum $B/pack_$VID.tar > $B/pack_$VID.tar.sha256
echo FULL-DONE $VID
