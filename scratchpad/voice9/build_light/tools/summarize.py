"""Collect the build_light numbers into RESULTS.json and one variant.json per variant folder (local, stdlib only)."""
import json, os, statistics
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice9/build_light'
R = f'{B}/res'
POD = '/workspace/taylor/voice9/build_light'


def jl(p): return [json.loads(l) for l in open(p) if l.strip()]


def sv(fn, name):
    v = json.load(open(f'{R}/{fn}'))['voices'][name]
    e, w = v['models']['ecapa'], v['models']['wavlm']
    return {'set': name, 'n_clips': v['n_clips'], 'ecapa_her': e['her_mean_k10'], 'ecapa_bound': 0.512, 'ecapa_her_z': e['her_z'],
            'ecapa_nearest': e['nearest_person'], 'ecapa_nearest_z': e['nearest_z'], 'ecapa_nearest_stranger': [e['nearest_stranger'], e['nearest_stranger_mean_k10']],
            'wavlm_her': w['her_mean_k10'], 'wavlm_bound': 0.960, 'wavlm_her_z': w['her_z'], 'wavlm_nearest': w['nearest_person'],
            'wavlm_nearest_z': w['nearest_z'], 'wavlm_nearest_stranger': [w['nearest_stranger'], w['nearest_stranger_mean_k10']],
            'pass': v['gate1_pass'], 'pass_with_0015_margin': v['gate1_pass_with_margin']}


def meter_line(d):
    k = d['key_measures']
    return {'youth_score': d['youth_score'], 'verdict': d['verdict'], 'model_age': k['dnn_age_years'], 'p_child_median': k['dnn_p_child'],
            'p_child_max_chunk': d['dnn'].get('dnn_p_child_max'), 'p_female': d['dnn'].get('dnn_p_female'), 'possible_minor_flag': d['exclude_candidate'],
            'f0_median_hz': round(k['f0_median'], 1), 'hnr_db_central': round(k['hnr_db_central'], 2), 'h1h2_db_central': round(k['h1h2_db_central'], 2),
            'flags': d['flags']}


# cheap blind screen (3 independent calls per clip, same judge prompt; labels were hidden from the judge)
J = json.load(open(f'{B}/judge/screen_out.json')); U = json.load(open(f'{B}/judge/unblind1.json'))
spend = sum(json.loads(l)['usd'] for l in open(f'{B}/judge/screen_out.json.spend.log') if l.strip())


def judge(clip):
    xs = [J[f'{clip}|{r}'] for r in range(3) if f'{clip}|{r}' in J and 'error' not in J[f'{clip}|{r}']]
    yn = lambda k: sum(str(x.get(k, '')).lower().startswith('y') for x in xs)
    return {'clip': U[clip], 'n_calls': len(xs), 'southern_us': [x['southern_us'] for x in xs],
            'southern_us_mean': round(statistics.mean(x['southern_us'] for x in xs), 2), 'accent_heard': [x['accent_heard'] for x in xs],
            'age_years': [x['age_years'] for x in xs], 'age_bracket': [x['age_bracket'] for x in xs],
            'could_be_under_18_yes': yn('could_be_under_18'), 'sounds_under_20_yes': yn('sounds_under_20'), 'old_lady_yes': yn('old_lady'),
            'matronly_yes': yn('matronly'), 'narrator_like_yes': yn('narrator_like'), 'rasp_yes': yn('rasp'),
            'natural_talking_mean': round(statistics.mean(x['natural_talking'] for x in xs), 2),
            'famous_person': [x['famous_person'] for x in xs if str(x['famous_person']).lower() not in ('none', '')]}


VARS = {
 'light_d85_U': {'cfg': 'd85p10', 'kept': True, 'mode': 'U (prompt continuation from the changed reference: her cadence and inflection carry over)',
                 'change': 'WORLD on her reference clips: formants x0.85 (down), pitch +1 st, no range stretch, no breath change',
                 'sv': ('sv_youthpick.json', 'light_d85_U_picked10y'), 'sv_all': ('sv_light_d85_U.json', 'light_d85_U_all'),
                 'pick': 'pick_youth_light_d85_U.json', 'meter': f'{B}/light_d85_U/meter_montage.jsonl', 'judge': ['clipC', 'clipH']},
 'light_d87_C': {'cfg': 'd87p10', 'kept': True, 'mode': 'C (reference for the timbre + a mood note per line; no prompt continuation)',
                 'change': 'WORLD on her reference clips: formants x0.87 (down), pitch +1 st, no range stretch, no breath change',
                 'sv': ('sv_youthpick.json', 'light_d87_C_picked10y'), 'sv_all': ('sv_light_d87_C.json', 'light_d87_C_all'),
                 'pick': 'pick_youth_light_d87_C.json', 'meter': f'{B}/light_d87_C/meter_montage.jsonl', 'judge': ['clipD', 'clipI']},
 'light_f112_C': {'cfg': 'f112p05', 'kept': False, 'mode': 'C (reference for the timbre + a mood note per line)',
                  'change': 'WORLD on her reference clips: formants x1.12 (up, the recipe cap), pitch +0.5 st, no range stretch, no breath change',
                  'sv': ('sv_light_f112_C.json', 'light_f112_C_picked10'), 'sv_all': ('sv_light_f112_C.json', 'light_f112_C_all'),
                  'pick': None, 'screen': 'screen_light_f112_C.json', 'meter': f'{B}/light_f112_C/meter.jsonl', 'judge': ['clipB']},
 'post_d85p10': {'cfg': 'post_d85p10', 'kept': False, 'mode': 'U from her UNCHANGED refs, then the WORLD change on the engine output (diagnostic)',
                 'change': 'WORLD on the engine OUTPUT: formants x0.85, pitch +1 st (the references were not changed)',
                 'sv': ('sv_post.json', 'post_d85p10_all'), 'sv_all': ('sv_post.json', 'post_d85p10_all'),
                 'pick': 'pick_youth_post_d85p10.json', 'meter': f'{B}/post_d85p10/meter_montage.jsonl', 'judge': ['clipF']},
}
out = {'stage': 'voice9 BUILD, recipe light', 'pod_dir': POD, 'judge_spend_usd': round(spend, 4), 'anchor_her_original': judge('clipA'),
       'control_plain_clone_lines1to3': judge('clipE'), 'control_plain_clone_same_takes_as_post': judge('clipG'), 'variants': {}}
for vid, c in VARS.items():
    gate1 = sv(*c['sv']); gate1_all = sv(*c['sv_all'])
    m = meter_line(jl(c['meter'])[0])
    if c['pick']:
        pk = json.load(open(f"{R}/{c['pick']}"))['pick']
        lines = {str(int(i) + 1): {'take': p['take'], 'wer': p['wer'], 'asr': p['asr'], 'f0_median': p['f0_median'], 'youth_score': p['youth'], 'model_age': p['age']} for i, p in pk.items()}
    else:
        sc = json.load(open(f"{R}/{c['screen']}"))['best']
        lines = {str(int(i) + 1): {'take': os.path.basename(b['file']), 'wer': b['wer'], 'asr': b['asr'], 'f0_median': b['f0_median']} for i, b in sc.items()}
    wer_max = max(l['wer'] for l in lines.values())
    js = [judge(k) for k in c['judge']]
    g2 = m['youth_score'] >= 6.5 and not m['possible_minor_flag'] and m['model_age'] >= 20
    g3 = m['verdict'] == 'young'
    g5 = wer_max <= 0.15
    rec = {'id': vid, 'kept_for_judging': c['kept'], 'engine': 'VoxCPM2 (Apache-2.0), cfg 2.0, 10 steps', 'mode': c['mode'], 'change_applied': c['change'],
           'takes_dir_pod': f"{POD}/takes/{c['cfg']}/vox_full", 'gate1_distinct_picked10': gate1, 'gate1_distinct_all_takes': gate1_all,
           'gate2_3_meter_montage': m, 'gate5_wer_max': wer_max, 'lines': lines, 'cheap_judge_screen': js,
           'gates_by_numbers': {'g1': gate1['pass'] and gate1_all['pass'], 'g2_meter': g2, 'g3_meter': g3, 'g5': g5,
                                'g2_judges_minor_majority': [j['could_be_under_18_yes'] >= 2 for j in js],
                                'g3_judges_rasp_majority': [j['rasp_yes'] >= 2 for j in js]}}
    out['variants'][vid] = rec
    if os.path.isdir(f'{B}/{vid}'):
        json.dump(rec, open(f'{B}/{vid}/variant.json', 'w'), indent=1)
json.dump(out, open(f'{B}/RESULTS.json', 'w'), indent=1)
for vid, r in out['variants'].items():
    g = r['gate1_distinct_picked10']
    print(vid, 'ECAPA', g['ecapa_her'], 'WavLM', g['wavlm_her'], 'z', g['ecapa_her_z'], 'all-z', r['gate1_distinct_all_takes']['ecapa_her_z'],
          '| meter', r['gate2_3_meter_montage']['youth_score'], r['gate2_3_meter_montage']['verdict'], r['gate2_3_meter_montage']['model_age'],
          r['gate2_3_meter_montage']['possible_minor_flag'], '| wer', r['gate5_wer_max'], '|', r['gates_by_numbers'],
          '| south', [j['southern_us_mean'] for j in r['cheap_judge_screen']], 'minor', [j['could_be_under_18_yes'] for j in r['cheap_judge_screen']],
          'rasp', [j['rasp_yes'] for j in r['cheap_judge_screen']])
print('anchor', out['anchor_her_original']['southern_us_mean'], 'plain clone l1-3', out['control_plain_clone_lines1to3']['southern_us_mean'],
      'plain clone same takes', out['control_plain_clone_same_takes_as_post']['southern_us_mean'], 'spend', out['judge_spend_usd'])
