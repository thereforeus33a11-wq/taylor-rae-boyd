R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts; B=/workspace/taylor/voice9/build_blend
TAKES=3 sh $R cbx -I $S/render9.py A30
sh $R help -I $S/screen9.py A30 --pack
sh $R help -I $S/sv9.py "pack_A30=$B/pack/A30/l?.wav" "all_A30=$B/takes/A30/cbx/l*_t*.wav"
echo CHAIN9-DONE
