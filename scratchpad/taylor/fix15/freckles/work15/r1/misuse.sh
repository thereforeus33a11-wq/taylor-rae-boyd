#!/bin/bash
# misuse, determinism and round-trip tests of the freckles15 CLI (r1 review). Output: misuse/results.txt
FR=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles
F14=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14
O=$FR/work15/r1/misuse
R=$O/results.txt
cd $FR
: > $R
ap() {  # name view clothed bare [extra args]
  n=$1; v=$2; c=$3; b=$4; shift 4
  mkdir -p $O/$n
  python3 freckles15.py apply --view $v --clothed $c --bare $b --out-clothed $O/$n/clothed.png --out-bare $O/$n/bare.png \
    --stats $O/$n/stats.json --dots $O/$n/dots.json --layer $O/$n/layer.npz --map $O/$n/map.npy --hand-factor 1.4 "$@" > $O/$n/log.txt 2>&1
  echo "$n exit $? : $(grep -E 'REFUSED|refused|acceptance:' $O/$n/log.txt | head -2 | tr '\n' ' ' | cut -c1-300)" >> $R
}
ap A_front_v14b_freckled front $F14/front/repose2/freck/clothed_fr.png $F14/front/repose2/freck/bare_fr.png &
ap B_back_v14_final back $F14/back/stages2/C_t07.png $F14/back/stages2/B_t07.png &
ap C_herleft_v14_final herleft $F14/herleft/clothed_v14.png $F14/herleft/bare_v14.png &
ap D_herright_as_herleft herleft $FR/demo/in/herright_clothed.png $FR/demo/in/herright_bare.png &
wait
ap E_v15_output_again herleft $FR/work15/r1/q_herleft_clothed.png $FR/work15/r1/q_herleft_bare.png &
ap F_force_v14b front $F14/front/repose2/freck/clothed_fr.png $F14/front/repose2/freck/bare_fr.png --force-input &
ap G_no_detect front $FR/demo/in/front_clothed.png $FR/demo/in/front_bare.png --no-detect &
ap H1_herleft herleft $FR/demo/in/herleft_clothed.png $FR/demo/in/herleft_bare.png &
wait
grep -o '"name": "[a-z_]*", "value": null, "limit": "must be evaluated"' $O/G_no_detect/log.txt | sort | uniq -c >> $R 2>/dev/null
ap H2_herleft herleft $FR/demo/in/herleft_clothed.png $FR/demo/in/herleft_bare.png &
ap I_dots_in herleft $FR/demo/in/herleft_clothed.png $FR/demo/in/herleft_bare.png --dots-in $O/H1_herleft/dots.json &
wait
for f in clothed.png bare.png dots.json map.npy; do cmp -s $O/H1_herleft/$f $O/H2_herleft/$f && echo "determinism $f identical" >> $R || echo "determinism $f DIFFERS" >> $R; done
for f in clothed.png bare.png; do cmp -s $O/H1_herleft/$f $O/I_dots_in/$f && echo "dots-in $f identical" >> $R || echo "dots-in $f DIFFERS" >> $R; done
python3 freckles15.py unrender --img $O/H1_herleft/bare.png --layer $O/H1_herleft/layer.npz --which bare --out $O/unr_bare.png >> $R 2>&1
python3 freckles15.py unrender --img $O/H1_herleft/clothed.png --layer $O/H1_herleft/layer.npz --which clothed --out $O/unr_clothed.png >> $R 2>&1
cmp -s $O/unr_bare.png $FR/demo/in/herleft_bare.png && echo "unrender bare == clean input (exact)" >> $R || python3 -c "
import numpy as np; from PIL import Image
a=np.asarray(Image.open('$O/unr_bare.png').convert('RGB')).astype(int); b=np.asarray(Image.open('$FR/demo/in/herleft_bare.png').convert('RGB')).astype(int)
print('unrender bare: max diff', abs(a-b).max(), 'px differing', int((abs(a-b).max(-1)>0).sum()))" >> $R
cmp -s $O/unr_clothed.png $FR/demo/in/herleft_clothed.png && echo "unrender clothed == clean input (exact)" >> $R || python3 -c "
import numpy as np; from PIL import Image
a=np.asarray(Image.open('$O/unr_clothed.png').convert('RGB')).astype(int); b=np.asarray(Image.open('$FR/demo/in/herleft_clothed.png').convert('RGB')).astype(int)
print('unrender clothed: max diff', abs(a-b).max(), 'px differing', int((abs(a-b).max(-1)>0).sum()))" >> $R
echo done >> $R
