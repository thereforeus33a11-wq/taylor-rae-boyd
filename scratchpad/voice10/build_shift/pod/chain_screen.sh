#!/bin/sh
# chain_screen.sh: WORLD refs for the whole grid, 2 screen takes of lines 1, 5, 9 per grid point (and a plain-clone
# control from her unmodified refs), montages for the youth meter, then measurements + distinctness for every point.
R=/workspace/taylor/voice10/inst/run10.sh; B=/workspace/taylor/voice10/build_shift; cd /workspace/taylor/voice10
GRID=$(sh $R help -c "import sys; sys.path.insert(0,'$B/pod'); from bs import LEVELS; print(','.join(k for k in LEVELS if k.startswith('p')))")
echo GRID $GRID
sh $R help $B/pod/mkrefs_shift.py $GRID,lite all || exit 1
sh $B/pod/gpuwait.sh || exit 1
CFGS=raw,$GRID TAG=screen NTAKES=2 LINES=0,4,8 sh $R vox $B/pod/render_vox_shift.py || exit 1
mkdir -p $B/mont
for c in raw $(echo $GRID | tr ',' ' '); do sh $R help $B/pod/mkmont.py $B/mont/screen_$c.wav "$B/takes/$c/vox_screen/l*_t*.wav" 0.4 >/dev/null; done
cd $B && tar cf $B/mont_screen.tar mont && sha256sum $B/mont_screen.tar > $B/mont_screen.tar.sha256
cd /workspace/taylor/voice10
SPEC="her_refs=/workspace/taylor/voice9/data/refs/v9r_0*.wav;ref_p6f80=$B/refs/p6f80/v9r_0*.wav;ref_p8f77=$B/refs/p8f77/v9r_0*.wav;ref_p4f86=$B/refs/p4f86/v9r_0*.wav"
for c in raw $(echo $GRID | tr ',' ' '); do SPEC="$SPEC;$c=$B/takes/$c/vox_screen/l*_t*.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_shift.py screen "$SPEC" || exit 1
echo CHAIN-SCREEN-DONE
