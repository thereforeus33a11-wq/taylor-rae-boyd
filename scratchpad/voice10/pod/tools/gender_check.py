"""Voice-based gender check of every stranger (metadata labels can be wrong): median F0 (Praat, 75-600 Hz, up to 12 clips)
and ECAPA centroid similarity to verified anchors: men = VCTK men (metadata M) + partner p345; women = the 5 voice7 sources + HER.
score = cos(person, men anchor) - cos(person, women anchor). Writes strangers/gender_check.json."""
import json, sys
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import f0_median
D = '/workspace/taylor/voice10/strangers'
P = json.load(open(f'{D}/people_v10.json'))
part = json.load(open(f'{D}/partner_people.json'))['partner_sents_used']
z = np.load(f'{D}/emb_cache.npz'); idx = {str(k).rsplit('|', 1)[0]: i for i, k in enumerate(z['keys'])}
def cent(ps):
    v = z['ecapa'][[idx[p] for p in ps]]; v = v / np.linalg.norm(v, axis=1, keepdims=True); c = v.mean(0); return c / np.linalg.norm(c)
C = {s: cent(ps) for s, ps in P.items()}; C['PARTNER'] = cent(part)
men_a = [s for s in P if s.startswith('vctk:')] + ['PARTNER']
wom_a = [s for s in P if s.startswith('v7src:')] + ['HER']
def anchor(ss, excl):
    v = np.mean([C[s] for s in ss if s != excl], 0); return v / np.linalg.norm(v)
f0 = json.load(open(f'{D}/people_f0_median.json'))
out = {}
for s in P:
    sc = float(anchor(men_a, s) @ C[s] - anchor(wom_a, s) @ C[s])
    out[s] = {'f0_median_hz': f0.get(s), 'ecapa_male_minus_female': round(sc, 3),
              'voice_reads': 'male' if (sc > 0 and f0.get(s, 999) < 165) else 'female' if (sc < 0 and f0.get(s, 0) >= 150) else 'unclear'}
json.dump(out, open(f'{D}/gender_check.json', 'w'), indent=1)
for s, v in out.items(): print(s, v['f0_median_hz'], v['ecapa_male_minus_female'], v['voice_reads'])
