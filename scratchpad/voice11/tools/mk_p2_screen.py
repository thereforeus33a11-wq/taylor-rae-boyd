"""Summarise the partner2 candidate screen (local, python -I): per speaker F0 / HNR / CPPS / jitter / shimmer over the 3 clips,
with each speaker's speaker-info.txt line (primary source copy fetched on the pod). Rule: a candidate counts as naturally
low and husky if F0 median <= 185 Hz AND HNR mean <= the candidates' median HNR; among those the lowest F0 wins, a
Southern region wins a tie within 10 Hz. Usage: mk_p2_screen.py SCREEN.json SPEAKER_INFO.txt OUT.json"""
import json, re, statistics as st, sys
scr, spk_info, out = sys.argv[1:4]
H = json.load(open(scr))
info = {}
for l in open(spk_info):
    p = l.split()
    if p and re.fullmatch(r'p\d{3}', p[0]): info[p[0]] = {'line': ' '.join(p), 'age': int(p[1]), 'gender': p[2], 'accent': p[3], 'region': ' '.join(p[4:])}
by = {}
for c in H['clips']:
    if 'skip' in c: continue
    by.setdefault(c['id'].split('_')[0], []).append(c)
rows = []
for s, cs in sorted(by.items()):
    m = lambda k: round(st.mean([c[k] for c in cs if c[k] is not None]), 2)
    rows.append({'speaker': s, 'n_clips': len(cs), 'clips': [c['id'] for c in cs], 'f0_median_hz': round(st.median([c['f0_median'] for c in cs]), 1),
                 'f0_p10_hz': m('f0_p10'), 'low_frac': m('low_frac'), 'fry_frac': m('fry_frac'), 'hnr_db': m('hnr_db'), 'cpps_db': m('cpps_db'),
                 'jitter_pct': m('jitter_local_pct'), 'shimmer_pct': m('shimmer_local_pct'), 'speaker_info': info.get(s)})
hmed = st.median([r['hnr_db'] for r in rows])
south = ('Tennessee', 'North Carolina', 'Alabama', 'Georgia', 'Texas', 'Kentucky', 'Virginia', 'Carolina', 'Mississippi', 'Louisiana', 'Arkansas')
for r in rows:
    r['naturally_low_and_husky'] = bool(r['f0_median_hz'] <= 185.0 and r['hnr_db'] <= hmed)
    r['southern_region'] = bool(r['speaker_info'] and any(x in r['speaker_info']['region'] for x in south))
q = sorted([r for r in rows if r['naturally_low_and_husky']], key=lambda r: r['f0_median_hz'])
pick = None
if q:
    pick = q[0]
    for r in q[1:]:
        if r['southern_region'] and not pick['southern_region'] and r['f0_median_hz'] - pick['f0_median_hz'] <= 10.0: pick = r; break
res = {'rule': __doc__.split('Rule: ')[1].split(' Usage')[0], 'candidates_hnr_median_db': hmed, 'speakers': rows,
       'pick': pick['speaker'] if pick else None}
json.dump(res, open(out, 'w'), indent=1)
for r in rows: print(r['speaker'], (r['speaker_info'] or {}).get('line'), r['f0_median_hz'], r['hnr_db'], r['cpps_db'], r['shimmer_pct'], r['naturally_low_and_husky'])
print('PICK', res['pick'])
