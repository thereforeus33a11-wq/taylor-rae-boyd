R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
sh $R help -I $S/mkpraat9.py b30 1.04 1.0 || exit 1
TAKES=2 sh $R vox -I $S/render_vox9.py V35p,V30p,V25p,V35
echo CHAIN7-DONE
