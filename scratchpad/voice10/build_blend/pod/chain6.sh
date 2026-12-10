cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend; RB=$B/refs_blend
sh inst/run10.sh help -I build_blend/scripts/mkworld10.py m40 2.0 u5 1.05 > /dev/null 2>&1 &
sh inst/run10.sh help -I build_blend/scripts/mkworld10.py m30 2.0 u5 1.05 > /dev/null 2>&1 &
wait
sh inst/run10.sh help -I build_blend/scripts/sv10.py refs_m40u5="$RB/m40u5/v9r_*.wav" refs_m30u5="$RB/m30u5/v9r_*.wav" 2>&1 | grep -E '^SV|Error|error'
(sh inst/run10.sh cbx -I build_blend/scripts/render10.py Nm40u5 > build_blend/logs/render_m40u5_cbx.log 2>&1 &)
sh inst/run10.sh vox -I build_blend/scripts/render_vox10.py Vum40u5 > build_blend/logs/render_m40u5_vox.log 2>&1
until grep -q CBX-DONE build_blend/logs/render_m40u5_cbx.log; do sleep 10; done
V=Vum40u5,Nm40u5
sh inst/run10.sh help -I build_blend/scripts/screen10.py $V --pack 2>&1 | grep -E '^PICK|Error|error'
A=""; for v in $(echo $V | tr ',' ' '); do A="$A pack_$v=$B/pack/$v/l*.wav all_$v=$B/takes/$v/*/l*_t*.wav"; done
sh inst/run10.sh help -I build_blend/scripts/sv10.py $A 2>&1 | grep -E '^SV|Error|error'
echo CHAIN6-DONE
