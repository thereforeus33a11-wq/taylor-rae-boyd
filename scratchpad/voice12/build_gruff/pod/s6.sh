#!/bin/sh
# build_gruff stage 6: pick + pack the six variants (G, B, P x no flattening / melody flattening keep 0.6),
# then gate 1 (sv12.py: ECAPA + WavLM-SV vs her, p345, p301; 57-stranger z) on each pack's 10 line files.
cd /workspace/taylor/voice12
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
L=build_gruff/logs; R="sh inst/run12.sh"; P=/workspace/taylor/voice12/build_gruff
$R help -I build_gruff/scripts/gpick.py G_noflat=full/a130s6_G G_flat=full/a130s6_G:full/a130s6_G_k060 \
  B_noflat=full/a130s6_B B_flat=full/a130s6_B:full/a130s6_B_k060 P_noflat=full/a130s6_P P_flat=full/a130s6_P:full/a130s6_P_k060 --pack > $L/pick.log 2>&1
grep PICK $L/pick.log | cut -c1-200
$R help -I tools/sv12.py gr_G_noflat="$P/G_noflat/l[0-9].wav" gr_G_flat="$P/G_flat/l[0-9].wav" gr_B_noflat="$P/B_noflat/l[0-9].wav" \
  gr_B_flat="$P/B_flat/l[0-9].wav" gr_P_noflat="$P/P_noflat/l[0-9].wav" gr_P_flat="$P/P_flat/l[0-9].wav" > $L/sv.log 2>&1
tail -n 8 $L/sv.log
echo "S6-DONE $(date -u +%T)"
