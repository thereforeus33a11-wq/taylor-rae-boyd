R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts; B=/workspace/taylor/voice9/build_blend
sh $R help -I $S/mkworld9.py b35 1.04 0.0 w || exit 1
sh $R help -I $S/mkworld9.py b40 1.04 0.0 w 2>/dev/null
TAKES=1 sh $R cbx -I $S/render9.py A35w
VE_W=0.15 TAKES=1 sh $R cbx -I $S/render9.py A35w
sh $R help -I $S/sv9.py "scr1_A35w=$B/takes/A35w/cbx/l*_t0.wav" "scr1_A35w_v15=$B/takes/A35w_v15/cbx/l*_t0.wav" "refs_b35w=$B/refs_blend/b35w/v9r_*.wav"
echo CHAIN11-DONE
