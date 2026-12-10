"""Separation of lineup MP3s from the round-7 'old' set on the youth meter (full and acoustic-only)."""
import json, sys, math, hashlib
V = sys.argv[1]; LINEUP_SUMS = sys.argv[2]
full = [json.loads(l) for l in open(V + '/work/meter_all.jsonl')]
acu = {json.loads(l)['file']: json.loads(l) for l in open(V + '/work/meter_nodnn.jsonl')}
sums = {}
for l in open(LINEUP_SUMS):
    p = l.split()
    if len(p) == 2: sums[p[1].split('/')[-1]] = p[0]
SPAN = {'dnn_age_years': 16.0, 'hnr_db_central': 2.3, 'h1h2_db_central': 1.95}   # meter anchor spans (0->10 points)
lin = [d for d in full if d['file'].split('/')[-1].startswith('Voice_')]
ctl = [d for d in full if not d['file'].split('/')[-1].startswith('Voice_')]
cuts = [d for d in ctl if '/controls/R7' in d['file']]
def km(d, k): return d['key_measures'][k]
def dist(a, b, keys):
    return math.sqrt(sum(((km(a, k) - km(b, k)) / SPAN[k]) ** 2 for k in keys))
out = {'controls': [], 'lineup': []}
for d in ctl:
    out['controls'].append({'file': d['file'], 'sha256': d.get('sha256'), 'youth_score': d['youth_score'], 'verdict': d['verdict'],
                            'age': km(d, 'dnn_age_years'), 'hnr': round(km(d, 'hnr_db_central'), 2), 'h1h2': round(km(d, 'h1h2_db_central'), 2),
                            'f0_median': round(km(d, 'f0_median'), 1), 'acoustic_only_score': acu.get(d['file'], {}).get('youth_score'),
                            'acoustic_only_verdict': acu.get(d['file'], {}).get('verdict')})
cmax = max(c['youth_score'] for c in out['controls']); amin = min(c['age'] for c in out['controls'])
cutmax = max(d['youth_score'] for d in cuts); cutamin = min(km(d, 'dnn_age_years') for d in cuts)
for d in lin:
    n = d['file'].split('/')[-1]
    sha = hashlib.sha256(open(d['file'], 'rb').read()).hexdigest()
    nn3 = min(ctl, key=lambda c: dist(d, c, SPAN))
    nn2 = min(ctl, key=lambda c: dist(d, c, ['hnr_db_central', 'h1h2_db_central']))
    a = acu.get(d['file'], {})
    out['lineup'].append({'file': n, 'sha256': sha, 'sha256_matches_lineup_SHA256SUMS': sums.get(n) == sha,
        'youth_score': d['youth_score'], 'verdict': d['verdict'], 'points': d['points'], 'flags': d['flags'],
        'exclude_candidate': d['exclude_candidate'], 'age_model_years': km(d, 'dnn_age_years'),
        'p_child_max': d['dnn']['dnn_p_child_max'], 'p_female': d['dnn']['dnn_p_female'],
        'hnr_db': round(km(d, 'hnr_db_central'), 2), 'h1h2_db': round(km(d, 'h1h2_db_central'), 2),
        'f0_median': round(km(d, 'f0_median'), 1), 'f0_p20': round(km(d, 'f0_p20'), 1), 'snr_db': d['quality']['snr_db'],
        'score_gap_to_oldest_control': round(d['youth_score'] - cmax, 2),
        'age_gap_to_youngest_control': round(amin - km(d, 'dnn_age_years'), 2),
        'score_gap_to_round7_cuts': round(d['youth_score'] - cutmax, 2),
        'age_gap_to_round7_cuts': round(cutamin - km(d, 'dnn_age_years'), 2),
        'nearest_control_3d': nn3['file'].split('/')[-1], 'nearest_control_3d_dist': round(dist(d, nn3, SPAN), 2),
        'nearest_control_acoustic_2d': nn2['file'].split('/')[-1], 'nearest_control_acoustic_2d_dist': round(dist(d, nn2, ['hnr_db_central', 'h1h2_db_central']), 2),
        'acoustic_only_score': a.get('youth_score'), 'acoustic_only_verdict': a.get('verdict')})
out['summary'] = {'control_max_score': cmax, 'control_min_age': amin, 'round7_cut_max_score': cutmax, 'round7_cut_min_age': cutamin,
                  'lineup_min_score': min(x['youth_score'] for x in out['lineup']), 'lineup_max_age': max(x['age_model_years'] for x in out['lineup']),
                  'span_units': SPAN}
json.dump(out, open(V + '/work/separation.json', 'w'), indent=1)
print(json.dumps(out['summary']))
for x in out['lineup']:
    print(x['file'], x['sha256_matches_lineup_SHA256SUMS'], x['youth_score'], x['age_model_years'], x['p_child_max'], x['score_gap_to_oldest_control'], x['age_gap_to_youngest_control'],
          x['nearest_control_3d'], x['nearest_control_3d_dist'], x['nearest_control_acoustic_2d'], x['nearest_control_acoustic_2d_dist'], x['acoustic_only_score'], x['acoustic_only_verdict'])
