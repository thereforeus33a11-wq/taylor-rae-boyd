R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
sh $R help -I $S/mkpraat9.py b25 1.04 1.0 || exit 1
TAKES=1 sh $R cbx -I $S/render9.py A35,A25,A35q,A25q,H35q,H25q
TAKES=1 sh $R vox -I $S/render_vox9.py V45,V35,V45p,V35p
echo CHAIN3-DONE
