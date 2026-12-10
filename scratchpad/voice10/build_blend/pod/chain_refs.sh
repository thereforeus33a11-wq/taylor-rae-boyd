cd /workspace/taylor/voice10
RB=build_blend/refs_blend
for c in b50 b40 b30; do sh inst/run10.sh help tools/f0stats.py files build_blend/res/f0_refs_$c.json 60 500 $RB/$c/v9r_*.wav > /dev/null 2>&1; done
python3 -c "
import json
for c in ['b50','b40','b30']:
    d=json.load(open('build_blend/res/f0_refs_'+c+'.json'))
    print(c, json.dumps(d.get('pooled', d.get('all', {})))[:400] if isinstance(d,dict) else '')
"
sh inst/run10.sh help -I build_blend/scripts/sv10.py refs_b50="$RB/b50/v9r_*.wav" refs_b40="$RB/b40/v9r_*.wav" refs_b30="$RB/b30/v9r_*.wav"
echo CHAIN-REFS-DONE
