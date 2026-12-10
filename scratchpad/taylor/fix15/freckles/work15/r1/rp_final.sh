#!/bin/bash
# the repaint test set for the README / calibration: writes demo/repaint/
FR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles
RV=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_tool
cd $FR
O=$FR/demo/repaint
mkdir -p $O
rm -f $O/*.json $O/*.png $O/*.txt
run() { v=$1; shift; python3 check_repaint15.py --view $v --clothed demo/in/${v}_clothed.png --bare demo/in/${v}_bare.png --out $O --hand-factor 1.4 "$@" > $O/log_${v}_$(echo "$@" | tr ' -/.' '____' | cut -c1-60).txt 2>&1; }
# the review's independent repaints (review/frk_tool/indep_repaint.py, ramp W 40 from its own tan lines; its
# d_in maps rp*/<view>_rp_din.npy): margin truth plus the repainter's own ramp
ext() { v=$1; c=$2; b=$3; c2=$4; b2=$5; tag=$6; din=$(dirname $c2)/${v}_rp_din.npy; python3 check_repaint15.py --view $v --clothed $c --bare $b --out $O --hand-factor 1.4 --repainted $c2 $b2 --ramp-map $din 40 --tag $tag > $O/log_${v}_$tag.txt 2>&1; }
(run front; run back; run front --med-e 0.3; run back --med-e 0.5; ext front $RV/in/front_clothed_clean.png $RV/in/front_bare_clean.png $RV/rp3/front_clothed_rp.png $RV/rp3/front_bare_rp.png review_rp3) &
(run herleft; run herright; run front --med-e 0.5; ext front $RV/in/front_clothed_clean.png $RV/in/front_bare_clean.png $RV/rp/front_clothed_rp.png $RV/rp/front_bare_rp.png review_rp) &
(run front --method lab; run back --method lab; run back --med-e 0.3; ext back $RV/in/back_clothed_clean.png $RV/in/back_bare_clean.png $RV/rp/back_clothed_rp.png $RV/rp/back_bare_rp.png review_rp) &
(run herleft --method lab; run herright --method lab; run front --crop-r 40 --w-crop 40; ext herleft $RV/in/herleft_clothed_clean.png $RV/in/herleft_bare_clean.png $RV/rp/herleft_clothed_rp.png $RV/rp/herleft_bare_rp.png review_rp; ext front $RV/in/front_clothed_clean.png $RV/in/front_bare_clean.png $RV/rp2/front_clothed_rp.png $RV/rp2/front_bare_rp.png review_rp2) &
wait
for f in $O/log_*.txt; do tail -n 4 $f; done > $O/summary.txt
echo done
