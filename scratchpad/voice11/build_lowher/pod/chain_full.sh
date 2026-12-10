#!/bin/sh
# chain_full.sh "CFG:VID CFG:VID ..." [EVTAG]: 3 full takes of all 10 lines per kept config (one engine load). A CFG that
# starts with 's' ('t') is a split variant: rendered from the 'lite' ('liteh20' = lite + h20 husk) refs (-2 st, x0.95) and then WORLD on the engine output
# (s<st>f<fm>[h<husk>] = total -st semitones, total formant fm/100). Then per variant: measurements + distinctness on all
# takes, pick + pack, distinctness on the picked 10, a tar of the pack for download.
R=/workspace/taylor/voice11/inst/run11.sh; B=/workspace/taylor/voice11/build_lowher; cd /workspace/taylor/voice11
PAIRS=$1; EV=${2:-1}
RCF=""; NL=0; NT=0
for p in $PAIRS; do c=${p%%:*}; case $c in s*) NL=1 ;; t*) NT=1 ;; *) RCF="$RCF,$c" ;; esac; done
[ $NL = 1 ] && RCF="$RCF,lite"
[ $NT = 1 ] && RCF="$RCF,liteh20"
RCF=${RCF#,}
sh $B/pod/gpuwait.sh || exit 1
CFGS=$RCF TAG=full NTAKES=3 sh $R vox $B/pod/render_vox_lh.py || exit 1
for p in $PAIRS; do c=${p%%:*}
  case $c in s*|t*)
    src=lite; case $c in t*) src=liteh20 ;; esac
    st=$(echo $c | sed 's/^[st]\([0-9]*\)f.*/\1/'); fm=$(echo $c | sed 's/^[st][0-9]*f\([0-9]*\).*/\1/'); hk=$(echo $c | sed -n 's/.*h\([0-9]*\)$/\1/p')
    pst=$((st - 2)); pfm=$(python3 -c "print(round($fm / 95, 4))")
    sh $R help $B/pod/post_world_lh.py $B/takes/$src/vox_full $c -$pst $pfm ${hk:-0} || exit 1 ;;
  esac
done
SPEC=""
for p in $PAIRS; do c=${p%%:*}; v=${p##*:}; SPEC="$SPEC;${v}_all=$B/takes/$c/vox_full/l*_t*.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py full$EV "${SPEC#;}" || exit 1
SPEC=""
for p in $PAIRS; do v=${p##*:}; sh $R help $B/pod/pack_lh.py full$EV ${v}_all $v || exit 1; SPEC="$SPEC;${v}_picked10=$B/picked/$v/l*_pick.wav"; done
sh $B/pod/gpuwait.sh || exit 1
sh $R help $B/pod/eval_lh.py picked$EV "${SPEC#;}" || exit 1
echo CHAIN-FULL-DONE $(date -u +%T)
