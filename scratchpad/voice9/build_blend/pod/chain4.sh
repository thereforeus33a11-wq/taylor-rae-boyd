R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
sh $R cbx -I $S/mkblend9.py 0.30 || exit 1
sh $R help -I $S/mkpraat9.py b35 1.0 1.0 f || exit 1
sh $R help -I $S/mkpraat9.py b35 1.04 0.0 g || exit 1
sh $R help -I $S/mkpraat9.py b30 1.0 1.0 f || exit 1
sh $R help -I $S/mkpraat9.py b30 1.02 0.0 h || exit 1
TAKES=1 sh $R cbx -I $S/render9.py A35f,A35g,A30,A30f,A30h,H30
echo CHAIN4-DONE
