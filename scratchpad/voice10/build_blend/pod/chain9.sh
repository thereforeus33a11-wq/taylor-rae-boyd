cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend; RB=$B/refs_blend
TAG=lo F0_BAND=105,140 REG_HI=150 sh inst/run10.sh help -I build_blend/scripts/screen10.py Vum50u5,Nm40u5 --pack 2>&1 | grep -E '^PICK|Error|error'
sh inst/run10.sh help -I build_blend/scripts/sv10.py pack_Vum50u5lo="$B/pack/Vum50u5lo/l*.wav" pack_Nm40u5lo="$B/pack/Nm40u5lo/l*.wav" 2>&1 | grep -E '^SV|Error|error'
echo REPICK-DONE
sh inst/run10.sh help -I build_blend/scripts/mkworld10.py m50 0.0 f5 1.05 2>&1 | grep DONE
sh inst/run10.sh help -I build_blend/scripts/sv10.py refs_m50f5="$RB/m50f5/v9r_*.wav" 2>&1 | grep -E '^SV|Error|error'
sh inst/run10.sh vox -I build_blend/scripts/render_vox10.py Vum50f5 > build_blend/logs/render_m50f5_vox.log 2>&1
TAG=lo F0_BAND=105,140 REG_HI=150 sh inst/run10.sh help -I build_blend/scripts/screen10.py Vum50f5 --pack 2>&1 | grep -E '^PICK|Error|error'
sh inst/run10.sh help -I build_blend/scripts/sv10.py pack_Vum50f5lo="$B/pack/Vum50f5lo/l*.wav" all_Vum50f5="$B/takes/Vum50f5/vox/l*_t*.wav" 2>&1 | grep -E '^SV|Error|error'
echo CHAIN9-DONE
