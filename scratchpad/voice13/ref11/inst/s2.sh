#!/bin/sh
# build_mix stage 2: render 5 candidates (3 takes x 10 lines, speech engine 2, A's call), screen + pack (Whisper WER, F0,
# naturalness), gate 1 on packs and all takes, husky measures on packs (+ round-10 A's pack for comparison), tar the packs.
cd /workspace/taylor/voice11
R="sh inst/run11.sh"; L=build_mix/logs
V="MX1=m70_a130:h MX2=t50_a130:h MX3=t50_a130h20:h MX4=t50f_a135f96:h MX5=t50f_a135:h"
$R vox -I build_mix/scripts/render11m.py $V > $L/render_s2.log 2>&1; grep -E "VARIANT-DONE|VOX-DONE|Error" $L/render_s2.log
$R help -I build_mix/scripts/screen11m.py MX1,MX2,MX3,MX4,MX5 --pack > $L/screen_s2.log 2>&1; grep -E "^PICK|SCREEN-DONE|Error" $L/screen_s2.log
A=""; for v in MX1 MX2 MX3 MX4 MX5; do A="$A pack_$v=build_mix/pack/$v/l[0-9].wav all_$v=build_mix/takes/$v/vox/l*_t*.wav"; done
$R help -I build_mix/scripts/sv11m.py $A > $L/sv_s2.log 2>&1; grep -E "^SV|SV-DONE|Error" $L/sv_s2.log
for v in MX1 MX2 MX3 MX4 MX5; do $R help -I tools/husky.py build_mix/res/husky_pack_$v.json "build_mix/pack/$v/l[0-9].wav" > $L/husky_$v.log 2>&1; done
$R help -I tools/husky.py build_mix/res/husky_pack_A10.json "/workspace/taylor/voice10/build_blend/pack/Vum50f5lo/l[0-9].wav" > $L/husky_A10.log 2>&1
cd build_mix && tar cf packs_s2.tar pack/MX1 pack/MX2 pack/MX3 pack/MX4 pack/MX5 res/pick_MX*.json res/sv_*MX*.json res/husky_pack_*.json && sha256sum packs_s2.tar > packs_s2.tar.sha256 && ls -la packs_s2.tar
echo "S2-DONE $(date -u +%T)"
