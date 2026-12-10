"""Stage B4: final chunk selection from candidates3 (filters + backchannel guard) -> selection.json for the pod.
Usage: python -I select_b4.py <stageA dir> <B3 dir> <coarse words_labeled.json> <out selection.json>"""
import json, re, sys
import numpy as np
A, B3, WL, OUT = sys.argv[1:5]
fw = np.load(f'{A}/ecapa_fine.npz'); fs = fw['start']; F = fw['emb'].astype(float); F /= np.linalg.norm(F, axis=1, keepdims=True)
cz = np.load(f'{B3}/fine_centroids.npz'); S = np.stack([F @ cz['A'], F @ cz['C'], F @ cz['K']], 1); marg = S[:, 0] - S[:, 1:].max(1)
r = np.load(f'{A}/rms.npz'); rt, rdb = r['t'], r['db']
act = np.array([rdb[(rt >= s) & (rt < s + 0.8)].mean() for s in fs])
W = json.load(open(WL))
BACK = re.compile(r"^(oh|yeah|right|mhm|mm|hmm|wow|okay|ok|exactly|absolutely|yes|no|cool|nice|um|uh|really)$", re.I)
C = json.load(open(f'{B3}/candidates3.json'))['chunks']
sel, drop = [], []
for c in C:
    why = []
    if c['excluded_range']: why.append('excluded range')
    if c['name_hit']: why.append('name')
    if c['family_hit']: why.append('family')
    if c['fine_bad_windows']: why.append('other speaker windows')
    if not (2.0 <= c['dur'] <= 15.0): why.append('duration')
    m = (fs >= c['start']) & (fs + 0.8 <= c['end']) & (act > -40) & (marg < 0.05)
    for k in np.where(m)[0]:
        ws = [re.sub(r"[^a-z']", '', w['w'].lower()) for w in W if w['e'] > fs[k] and w['s'] < fs[k] + 0.8]
        if any(BACK.match(x) for x in ws if x):
            why.append(f'weak window on a backchannel word at {fs[k] + 0.4:.1f}s'); break
    (drop if why else sel).append((c, why))
chunks = []
for n, (c, _) in enumerate(sorted(sel, key=lambda x: x[0]['start'])):
    chunks.append({'id': f'v9s_{n + 1:03d}', 'start': c['start'], 'end': c['end'], 'text': c['text'],
                   'fine_marg_min_active': c['fine_marg_min_active'], 'fine_simA_mean': c['fine_simA_mean']})
json.dump({'chunks': chunks, 'dropped': [{'start': c['start'], 'dur': c['dur'], 'why': w} for c, w in drop]}, open(OUT, 'w'), indent=1)
print('selected', len(chunks), 'minutes', round(sum(c['end'] - c['start'] for c in chunks) / 60, 2), '| dropped', len(drop))
for c, w in drop:
    if any('backchannel' in x for x in w): print('  backchannel drop', c['start'], w)
