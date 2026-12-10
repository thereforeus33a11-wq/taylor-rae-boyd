#!/bin/sh
# chain_screen.sh: WORLD refs for the whole lowher grid (+ husk levels + the 'lite' pre-shift), ref husk measures,
# 2 screen takes of lines 1, 5, 9 per grid point, one controllable-clone diagnostic, the split (post) variants from 'lite',
# 16 kHz meter montages, then measurements + distinctness for every point.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
GRID=$(sh $R help -c "import sys; sys.path.insert(0,'$B/pod'); from bl import LEVELS; print(','.join(k for k in LEVELS if k != 'raw' and not k.endswith('h5')))")
echo GRID $GRID
sh $R help $B/pod/mkrefs_lh.py $GRID all || exit 1
for c in p4f92h20 p4f89 p4f89h20 p4f89h30 p5f89h20 p5f89h30; do sh $R help -I tools/husky.py $B/res/refs_husky_$c.json "$B/refs/$c/v9r_*.wav" > /dev/null 2>&1; done
[ -f $B/res/refs_husky_her.json ] || sh $R help -I tools/husky.py $B/res/refs_husky_her.json $(sh $R help -c "import sys; sys.path.insert(0,'$B/pod'); from bl import REF_IDS, REFS_IN; print(' '.join(f'{REFS_IN}/{r}.wav' for r in REF_IDS))") > /dev/null 2>&1
echo "refs done $(date -u +%T)"
sh $B/pod/gpuwait.sh || exit 1
CFGS=$GRID TAG=screen NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_lh.py || exit 1
sh $B/pod/gpuwait.sh || exit 1
MODE=C NOTE='a low, husky, slightly gravelly adult voice, relaxed Southern drawl' CFGS=p5f89 TAG=screenC NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_lh.py || exit 1
echo "render done $(date -u +%T)"
POST=""
for st in 3 4 5; do for fm in 95 92 89; do
  pst=$((st - 2)); pfm=$(python3 -c "print(round($fm / 95, 4))")
  sh $R help $B/pod/post_world_lh.py $B/takes/lite/vox_screen s${st}f${fm} -$pst $pfm || exit 1
  POST="$POST s${st}f${fm}"
done; done
echo "post done $(date -u +%T)"
mkdir -p $B/mont
SPEC=""
for c in $(echo $GRID | tr ',' ' ') $POST; do
  sh $R help $B/pod/mkmeter.py $B/mont/screen_$c.flac "$B/takes/$c/vox_screen/l*_t*.wav" 0.4 >/dev/null
  SPEC="$SPEC;$c=$B/takes/$c/vox_screen/l*_t*.wav"
done
sh $R help $B/pod/mkmeter.py $B/mont/screen_C_p5f89.flac "$B/takes/p5f89/vox_screenC/l*_t*.wav" 0.4 >/dev/null
SPEC="$SPEC;C_p5f89=$B/takes/p5f89/vox_screenC/l*_t*.wav"
cd $B && tar cf $B/mont_screen.tar mont && sha256sum $B/mont_screen.tar > $B/mont_screen.tar.sha256
cd /workspace/taylor/voice11
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py screen "${SPEC#;}" || exit 1
echo CHAIN-SCREEN-DONE $(date -u +%T)
