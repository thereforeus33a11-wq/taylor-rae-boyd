R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
sh $R cbx -I $S/mkblend3.py e2_9101 t50a:0.50,0.25,0.25 t45a:0.45,0.30,0.25 t40a:0.40,0.30,0.30 || exit 1
sh $R cbx -I $S/mkblend3.py e1_9103 t50b:0.50,0.25,0.25 t45b:0.45,0.30,0.25 || exit 1
TAKES=1 sh $R cbx -I $S/render9.py H_t50a,A_t50a,H_t45a,A_t45a,A_t40a,H_t50b,A_t45b
echo CHAIN5-DONE
