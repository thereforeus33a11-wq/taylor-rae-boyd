R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts; B=/workspace/taylor/voice9/build_blend
VE_W=0.30 TAKES=1 sh $R cbx -I $S/render9.py A35g
VE_W=0.15 TAKES=1 sh $R cbx -I $S/render9.py A35g,A35
sh $R help -I $S/sv9.py "scr1_A35g_v30=$B/takes/A35g_v30/cbx/l*_t0.wav" "scr1_A35g_v15=$B/takes/A35g_v15/cbx/l*_t0.wav" "scr1_A35_v15=$B/takes/A35_v15/cbx/l*_t0.wav"
echo CHAIN10-DONE
