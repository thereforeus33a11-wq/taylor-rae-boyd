#!/bin/sh
# build_mix stage 3: three-way refs (t50) raised to ~145 Hz (formants x1.00 and x1.02); renders with the 'g' drive map
# (bright -> v9r_008): MX6 = t50_a145f102, MX7 = t50_a145, MX8 = t50_a130 (= MX2 with the bright fix). Then screen/pack,
# gate 1 (refs, packs, all takes), husky measures, tar.
cd /workspace/taylor/voice11
R="sh inst/run11.sh"; L=build_mix/logs
w() { $R help -I build_mix/scripts/world11m.py $1 $2 $3 $4 $5 > $L/world_$5.log 2>&1; }
w t50 auto:145 1.02 0 t50_a145f102 & w t50 auto:145 1.00 0 t50_a145 &
wait; grep -h "auto pitch\|WORLD-DONE\|Error" $L/world_t50_a145*.log
$R vox -I build_mix/scripts/render11m.py MX6=t50_a145f102:g MX7=t50_a145:g MX8=t50_a130:g > $L/render_s3.log 2>&1; grep -E "VARIANT-DONE|VOX-DONE|Error" $L/render_s3.log
$R help -I build_mix/scripts/screen11m.py MX6,MX7,MX8 --pack > $L/screen_s3.log 2>&1; grep -E "^PICK|SCREEN-DONE|Error" $L/screen_s3.log
A="refs_t50_a145f102=build_mix/refs/t50_a145f102/v9r_*.wav refs_t50_a145=build_mix/refs/t50_a145/v9r_*.wav"
for v in MX6 MX7 MX8; do A="$A pack_$v=build_mix/pack/$v/l[0-9].wav all_$v=build_mix/takes/$v/vox/l*_t*.wav"; done
$R help -I build_mix/scripts/sv11m.py $A > $L/sv_s3.log 2>&1; grep -E "^SV|SV-DONE|Error" $L/sv_s3.log
for v in MX6 MX7 MX8; do $R help -I tools/husky.py build_mix/res/husky_pack_$v.json "build_mix/pack/$v/l[0-9].wav" > $L/husky_$v.log 2>&1; done
cd build_mix && tar cf packs_s3.tar pack/MX6 pack/MX7 pack/MX8 res/pick_MX[678].json res/sv_*MX[678].json res/sv_refs_t50_a145*.json res/husky_pack_MX[678].json && sha256sum packs_s3.tar > packs_s3.tar.sha256 && ls -la packs_s3.tar
echo "S3-DONE $(date -u +%T)"
