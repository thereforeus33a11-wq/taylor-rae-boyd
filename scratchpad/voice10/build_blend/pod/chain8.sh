cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend; RB=$B/refs_blend
sh inst/run10.sh help -I build_blend/scripts/mkworld10.py m40 2.0 u7 1.07 2>&1 | grep DONE
sh inst/run10.sh help -I build_blend/scripts/sv10.py refs_m40u7="$RB/m40u7/v9r_*.wav" 2>&1 | grep -E '^SV|Error|error'
sh inst/run10.sh vox -I build_blend/scripts/render_vox10.py Vum40u7 > build_blend/logs/render_m40u7_vox.log 2>&1
sh inst/run10.sh help -I build_blend/scripts/screen10.py Vum40u7 --pack 2>&1 | grep -E '^PICK|Error|error'
sh inst/run10.sh help -I build_blend/scripts/sv10.py pack_Vum40u7="$B/pack/Vum40u7/l*.wav" all_Vum40u7="$B/takes/Vum40u7/vox/l*_t*.wav" 2>&1 | grep -E '^SV|Error|error'
echo CHAIN8-DONE
