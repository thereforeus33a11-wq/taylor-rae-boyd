cd /workspace/taylor/voice10
RB=/workspace/taylor/voice10/build_blend/refs_blend
sh inst/run10.sh help -I build_blend/scripts/mkprompt10.py 2.0 2>&1 | grep -vE 'Warn|warn'
sh inst/run10.sh cbx -I build_blend/scripts/vcprobe2.py Ht_x50=p_typ_raw:0.5 Hr_x50=p_hi_raw:0.5 Hr_x30=p_hi_raw:0.3 H2_x50=p_hi_w20:0.5:all H2_x40=p_hi_w20:0.4 H2_x30=p_hi_w20:0.3:all H2_x60=p_hi_w20:0.6 2>&1 | grep -E 'done|DONE|Error|error'
for c in Ht_x50 Hr_x50 Hr_x30 H2_x50 H2_x40 H2_x30 H2_x60; do printf "$c "; sh inst/run10.sh help tools/f0stats.py files build_blend/res/f0_probe2_$c.json 60 500 $RB/probe2/$c/v9r_029.wav $RB/probe2/$c/v9r_037.wav $RB/probe2/$c/v9r_053.wav 2>/dev/null | python3 -c "import json,sys;d=json.loads(sys.stdin.read());print(d['median_hz'],d['p5_hz'],d['p95_hz'],d['low_frames_frac'],d.get('modal',{}).get('median_hz'))"; done
sh inst/run10.sh help -I build_blend/scripts/sv10.py probe_H2_x50="$RB/probe2/H2_x50/v9r_*.wav" probe_H2_x30="$RB/probe2/H2_x30/v9r_*.wav" refs_b50="$RB/b50/v9r_*.wav" 2>&1 | grep -E '^SV|Error|error'
echo PROBE2-CHAIN-DONE
