cd /workspace/taylor/voice10
B=/workspace/taylor/voice10/build_blend; RB=$B/refs_blend
for c in m50 m60 m70; do
  sh inst/run10.sh help -I build_blend/scripts/mkworld10.py $c 2.0 p20 > /dev/null 2>&1 &
  sh inst/run10.sh help -I build_blend/scripts/mkworld10.py $c 2.0 u5 1.05 > /dev/null 2>&1 &
  sh inst/run10.sh help -I build_blend/scripts/mkworld10.py $c 2.0 d5 0.95 > /dev/null 2>&1 &
done
wait
echo WORLD-ALL-DONE
A=""; for c in m50 m60 m70; do for s in p20 u5 d5; do A="$A refs_$c$s=$RB/$c$s/v9r_*.wav"; done; done
sh inst/run10.sh help -I build_blend/scripts/sv10.py $A 2>&1 | grep -E '^SV|Error|error'
for c in m60p20 m60u5 m60d5; do printf "F0 $c "; sh inst/run10.sh help tools/f0stats.py files build_blend/res/f0_refs_$c.json 60 500 $RB/$c/v9r_*.wav 2>/dev/null | python3 -c "import json,sys;d=json.loads(sys.stdin.read());print(d['median_hz'],d['p5_hz'],d['p95_hz'])"; done
echo CHAIN4-DONE
