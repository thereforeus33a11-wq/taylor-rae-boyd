cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend
EXAG_CAP=0.7 TAKES=6 LINES=3,7,8 sh inst/run10.sh cbx -I build_blend/scripts/render10.py Nm40u5 2>&1 | grep -E 'VARIANT|DONE|Error|error'
V=Vum50u5,Vum40u5,Nm40u5
sh inst/run10.sh help -I build_blend/scripts/screen10.py $V --pack 2>&1 | grep -E '^PICK|Error|error'
A=""; for v in $(echo $V | tr ',' ' '); do A="$A pack_$v=$B/pack/$v/l*.wav"; done
sh inst/run10.sh help -I build_blend/scripts/sv10.py $A all_Nm40u5_6t="$B/takes/Nm40u5/cbx/l*_t*.wav" 2>&1 | grep -E '^SV|Error|error'
echo CHAIN7-DONE
