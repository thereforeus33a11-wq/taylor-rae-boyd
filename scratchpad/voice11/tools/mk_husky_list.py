"""Build voice11/prep/her_low_husky_clips.json from husky.py output(s) (local, python -I).
  mk_husky_list.py OUT.json HUSKY_JSON [HUSKY_JSON_REFS]"""
import json, sys
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
out, hj = sys.argv[1], sys.argv[2]
hr = sys.argv[3] if len(sys.argv) > 3 else None
H = json.load(open(hj))
man = {}
for l in open(f'{S}/voice9/data/dataset_manifest.jsonl'):
    if l.strip():
        r = json.loads(l); man[r['id']] = r
M9 = json.load(open(f'{S}/voice9/data/manifest.json'))
refs = {c['id']: c for c in M9['refs']['clips']}
ref_of = {}
for rid, c in refs.items():
    for d in c.get('overlaps_dataset_clips', []): ref_of.setdefault(d, []).append(rid)
KEEP = ('dur_s', 'voiced_frac', 'f0_median', 'f0_p5', 'f0_p10', 'f0_p90', 'low_frac', 'fry_frac', 'jitter_local_pct', 'shimmer_local_pct',
        'hnr_db', 'cpps_db', 'score_low', 'score_fry', 'score_husky', 'score_combined', 'moment_seconds', 'moments')


def row(c, src):
    d = {'id': c['id'], 'set': src}
    if c['id'] in man:
        d.update(text=man[c['id']]['text'], pod_file=f"/workspace/taylor/voice9/data/{man[c['id']]['file']}", inside_refs=ref_of.get(c['id'], []))
    if c['id'] in refs:
        d.update(text=refs[c['id']]['text'], mood=refs[c['id']]['mood'], pod_file=refs[c['id']]['file_pod'], overlaps_dataset_clips=refs[c['id']].get('overlaps_dataset_clips'))
    d.update({k: c.get(k) for k in KEEP})
    return d


clips = [c for c in H['clips'] if 'skip' not in c]
byid = {c['id']: c for c in clips}
rk = H['rank_combined']
res = {'what': "Her clips ranked for low register, natural vocal fry and husky (breathy/rough) moments: the best references for a gruff read. "
               "Her real speech (CC BY source); use only as engine references, and every output must still pass the distinctness gate.",
       'method': H['method'], 'source_set': hj.split('/')[-1], 'n_clips': H['n_clips'], 'set_medians': H['set_medians'],
       'how_to_read': {'low': 'F0 median lower and more frames < 150 Hz', 'fry': 'share of voiced frames < 100 Hz or < 0.55 x her median (creak / octave-down periods)',
                       'husky': 'lower HNR and CPPS, higher shimmer and jitter (breathier / rougher)', 'moments': 'time ranges (s) inside the clip with low / fry / husky windows'},
       'top_gruff_refs_combined': [row(byid[i], 'dataset' if i.startswith('v9s') else 'refs') for i in rk[:12]],
       'top_low': H['rank_low'][:8], 'top_fry': H['rank_fry'][:8], 'top_husky': H['rank_husky'][:8],
       'skipped': [c['id'] for c in H['clips'] if 'skip' in c], 'all_ranked_combined': rk}
if hr:
    R = json.load(open(hr))
    res['refs20'] = {'source_set': hr.split('/')[-1], 'rank_combined': R['rank_combined'], 'rank_low': R['rank_low'][:6], 'rank_fry': R['rank_fry'][:6],
                     'rank_husky': R['rank_husky'][:6], 'set_medians': R['set_medians'],
                     'top6': [row(c, 'refs') for c in sorted([c for c in R['clips'] if 'skip' not in c], key=lambda c: -c['score_combined'])[:6]]}
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
print('top combined', rk[:12]); print('low', H['rank_low'][:8]); print('fry', H['rank_fry'][:8]); print('husky', H['rank_husky'][:8])
