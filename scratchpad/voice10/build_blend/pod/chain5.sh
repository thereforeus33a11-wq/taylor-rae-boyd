cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend
until grep -q CBX-DONE build_blend/logs/render_m50u5_cbx.log; do sleep 10; done
V=${1:-Vum50u5,Nm50u5,Am50u5}
sh inst/run10.sh help -I build_blend/scripts/screen10.py $V --pack 2>&1 | grep -E '^PICK|Error|error'
A=""; for v in $(echo $V | tr ',' ' '); do A="$A pack_$v=$B/pack/$v/l*.wav all_$v=$B/takes/$v/*/l*_t*.wav"; done
sh inst/run10.sh help -I build_blend/scripts/sv10.py $A 2>&1 | grep -E '^SV|Error|error'
echo CHAIN5-DONE
