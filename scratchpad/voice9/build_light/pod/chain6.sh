#!/bin/sh
# chain6: plain re-performance from her unmodified refs (3 U takes), then the light WORLD change on the OUTPUT (x0.87 and
# x0.85, +1 st); screen, distinctness, export for the meter
R=/workspace/taylor/voice9/inst/run9.sh; B=/workspace/taylor/voice9/build_light; cd /workspace/taylor/voice9
sh $B/pod/gpuwait.sh || exit 1
CFGS=raw TAG=full MODES=U,U,U sh $R vox $B/pod/render_vox_light.py || exit 1
sh $R help $B/pod/post_world.py raw d87p10 &
sh $R help $B/pod/post_world.py raw d85p10 &
wait
sh $B/pod/gpuwait.sh || exit 1
for L in d87p10 d85p10; do
  V=post_$L
  PACK=1 sh $R help $B/pod/screen_light.py $V $B/takes/post_$L/vox_full
  sh $R help $B/pod/export_takes.py post_$L $V
done
sh $R help $B/pod/sv_light.py post "post_d87p10_all=$B/takes/post_d87p10/vox_full/l*_t*.wav;post_d85p10_all=$B/takes/post_d85p10/vox_full/l*_t*.wav;rawU_full_all=$B/takes/raw/vox_full/l*_t*.wav"
echo CHAIN6-DONE
