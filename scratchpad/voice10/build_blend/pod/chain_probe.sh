cd /workspace/taylor/voice10
RB=/workspace/taylor/voice10/build_blend/refs_blend
sh inst/run10.sh cbx -I build_blend/scripts/vcprobe10.py
for c in P_x0 P_x50 P_x30 P_x70 HP_x0 PH_x50 P_own; do printf "$c "; sh inst/run10.sh help tools/f0stats.py files build_blend/res/f0_probe_$c.json 60 500 $RB/probe/$c/v9r_*.wav 2>/dev/null | python3 -c "import json,sys;d=json.loads(sys.stdin.read());print(d['median_hz'],d['p5_hz'],d['p95_hz'],d['low_frames_frac'],d.get('modal',{}).get('median_hz'))"; done
for c in b50 b30; do printf "$c-same3 "; sh inst/run10.sh help tools/f0stats.py files build_blend/res/f0_probe_$c.json 60 500 $RB/$c/v9r_029.wav $RB/$c/v9r_037.wav $RB/$c/v9r_053.wav 2>/dev/null | python3 -c "import json,sys;d=json.loads(sys.stdin.read());print(d['median_hz'],d['p5_hz'],d['p95_hz'],d['low_frames_frac'],d.get('modal',{}).get('median_hz'))"; done
echo PROBE-CHAIN-DONE
