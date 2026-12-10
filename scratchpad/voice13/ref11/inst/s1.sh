#!/bin/sh
# build_mix stage 1: p301 low prompt, VC mixes (one engine at a time), WORLD touches in parallel (CPU), gate-1 on the refs.
cd /workspace/taylor/voice11
R="sh inst/run11.sh"; L=build_mix/logs; mkdir -p $L
$R help -I build_mix/scripts/mkprompt11m.py -2.0 > $L/prompt.log 2>&1; tail -n 2 $L/prompt.log
$R cbx -I build_mix/scripts/mkmix11.py m50:0.5:0.5:0:p345hi m60:0.6:0.4:0:p345hi m70:0.7:0.3:0:p345hi t50:0.5:0.25:0.25:p345hi \
   f50:0.5:0:0.5:p301_lo_raw t50f:0.5:0.25:0.25:p301_lo_raw > $L/mix.log 2>&1; grep -E "cross|built|MIX-DONE|Error|error" $L/mix.log | tail -n 9
w() { $R help -I build_mix/scripts/world11m.py $1 $2 $3 $4 $5 > $L/world_$5.log 2>&1; }
w m60 auto:130 1.00 0 m60_a130 & w m70 auto:130 1.00 0 m70_a130 & w m50 auto:130 1.00 0 m50_a130 &
w m60 auto:130 0.96 0 m60_a130f96 & w t50 auto:130 1.00 0 t50_a130 & w t50 auto:130 0.96 0 t50_a130f96 &
w f50 auto:135 0.96 0 f50_a135f96 & w f50 auto:135 0.93 0 f50_a135f93 & w t50f auto:135 0.96 0 t50f_a135f96 &
w t50f auto:135 1.00 0 t50f_a135 & w m60 auto:130 1.00 0.2 m60_a130h20 & w t50 auto:130 1.00 0.2 t50_a130h20 &
wait
grep -h "auto pitch\|WORLD-DONE\|Error" $L/world_*.log
A=""
for c in m60 t50 f50 t50f m60_a130 m70_a130 m50_a130 m60_a130f96 t50_a130 t50_a130f96 f50_a135f96 f50_a135f93 t50f_a135f96 t50f_a135 m60_a130h20 t50_a130h20; do
  A="$A refs_$c=build_mix/refs/$c/v9r_*.wav"; done
$R help -I build_mix/scripts/sv11m.py $A > $L/sv_refs.log 2>&1; grep -E "^SV|SV-DONE|Error" $L/sv_refs.log
echo "S1-DONE $(date -u +%T)"
