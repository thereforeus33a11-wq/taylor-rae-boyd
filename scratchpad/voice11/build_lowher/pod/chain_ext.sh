#!/bin/sh
# chain_ext.sh: the extension screen (same method as chain_screen.sh): refs for the extension levels, 2 screen takes of
# lines 1, 5, 9 each, split variants from 'lite' (s*) and from 'liteh20' (t*), meter montages, measurements.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
EXT=p5f86,p5f86h20,p6f89,p6f89h20,p6f86,p6f86h20,liteh20
sh $R help $B/pod/mkrefs_lh.py $EXT all || exit 1
sh $R help -I tools/husky.py $B/res/refs_husky_liteh20.json "$B/refs/liteh20/v9r_*.wav" > /dev/null 2>&1
sh $R help -I tools/husky.py $B/res/refs_husky_lite.json "$B/refs/lite/v9r_*.wav" > /dev/null 2>&1
sh $B/pod/gpuwait.sh || exit 1
CFGS=$EXT TAG=screen NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_lh.py || exit 1
echo "render done $(date -u +%T)"
POST=""
for x in s5f86 s5f87 s6f89 s6f86 t5f89 t5f86 t6f89; do
  src=lite; case $x in t*) src=liteh20 ;; esac
  st=$(echo $x | sed 's/^[st]\([0-9]*\)f.*/\1/'); fm=$(echo $x | sed 's/^[st][0-9]*f\([0-9]*\).*/\1/')
  pst=$((st - 2)); pfm=$(python3 -c "print(round($fm / 95, 4))")
  sh $R help $B/pod/post_world_lh.py $B/takes/$src/vox_screen $x -$pst $pfm || exit 1
  POST="$POST $x"
done
echo "post done $(date -u +%T)"
mkdir -p $B/mont2; SPEC=""
for c in $(echo $EXT | tr ',' ' ') $POST; do
  sh $R help $B/pod/mkmeter.py $B/mont2/screen_$c.flac "$B/takes/$c/vox_screen/l*_t*.wav" 0.4 >/dev/null
  SPEC="$SPEC;$c=$B/takes/$c/vox_screen/l*_t*.wav"
done
cd $B && tar cf $B/mont_ext.tar mont2 && sha256sum $B/mont_ext.tar > $B/mont_ext.tar.sha256
cd /workspace/taylor/voice11
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py ext "${SPEC#;}" || exit 1
echo CHAIN-EXT-DONE $(date -u +%T)
