R=/workspace/taylor/voice9/inst/run9.sh; S=/workspace/taylor/voice9/build_blend/scripts
sh $R cbx -I $S/mkblend9.py 0.35,0.25 || exit 1
for c in b55 b45 b35; do sh $R help -I $S/mkpraat9.py $c 1.04 1.0 || exit 1; done
TAKES=1 sh $R cbx -I $S/render9.py H45,H35,H25,H55p,H45p,H35p,A45p
echo CHAIN2-DONE
