R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
TAKES=3 sh $R cbx -I $S/render9.py A35g
TAKES=3 MODES=u,c,c sh $R vox -I $S/render_vox9.py V35p
echo CHAIN8-DONE
