cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend; RB=$B/refs_blend
sh inst/run10.sh cbx -I build_blend/scripts/mkblend10m.py 0.5,0.4,0.3,0.6,0.7 2>&1 | grep -E 'built|DONE|Error|error'
for c in m50 m40 m30 m60 m70; do printf "F0 refs $c "; sh inst/run10.sh help tools/f0stats.py files build_blend/res/f0_refs_$c.json 60 500 $RB/$c/v9r_*.wav 2>/dev/null | python3 -c "import json,sys;d=json.loads(sys.stdin.read());print(d['median_hz'],d['p5_hz'],d['p95_hz'],d['range_p5_p95_st'],d['low_frames_frac'])"; done
sh inst/run10.sh help -I build_blend/scripts/sv10.py refs_m50="$RB/m50/v9r_*.wav" refs_m40="$RB/m40/v9r_*.wav" refs_m30="$RB/m30/v9r_*.wav" refs_m60="$RB/m60/v9r_*.wav" refs_m70="$RB/m70/v9r_*.wav" 2>&1 | grep -E '^SV|Error|error'
TAKES=1 sh inst/run10.sh cbx -I build_blend/scripts/render10.py Am50,Am70 2>&1 | grep -E 'VARIANT|DONE|Error|error'
TAKES=1 sh inst/run10.sh vox -I build_blend/scripts/render_vox10.py Vum50,Vcm50,Vum70 2>&1 | grep -E 'VARIANT|DONE|Error|error'
sh inst/run10.sh help -I build_blend/scripts/screen10.py A50,A40,A30,Am50,Am70,Vum50,Vcm50,Vum70 2>&1 | grep -E '^PICK|Error|error'
sh inst/run10.sh help -I build_blend/scripts/sv10.py A50="$B/takes/A50/cbx/l*_t0.wav" A30="$B/takes/A30/cbx/l*_t0.wav" Am50="$B/takes/Am50/cbx/l*_t0.wav" Am70="$B/takes/Am70/cbx/l*_t0.wav" Vum50="$B/takes/Vum50/vox/l*_t0.wav" Vcm50="$B/takes/Vcm50/vox/l*_t0.wav" Vum70="$B/takes/Vum70/vox/l*_t0.wav" 2>&1 | grep -E '^SV|Error|error'
echo CHAIN3-DONE
