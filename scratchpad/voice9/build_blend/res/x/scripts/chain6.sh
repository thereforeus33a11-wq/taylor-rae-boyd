R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
sh $R cbx -I $S/mkblend3.py e2_9103 c30a:0.30,0.45,0.25 c35a:0.35,0.40,0.25 || exit 1
sh $R cbx -I $S/mkblend3.py e1_9102 c30b:0.30,0.45,0.25 c35b:0.35,0.40,0.25 || exit 1
TAKES=1 sh $R cbx -I $S/render9.py A_c30a,H_c30a,A_c35a,H_c35a,A_c30b,H_c30b,A_c35b,H_c35b
echo CHAIN6-DONE
