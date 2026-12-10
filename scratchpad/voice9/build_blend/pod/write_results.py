import json, hashlib, os, glob, sys
BB = sys.argv[1]; X = BB + '/res/x'
def sv(n):
    o = json.load(open(f'{X}/res/sv_{n}.json')); r = {}
    for M in ('ecapa', 'wavlm'):
        m = o['models'][M]; r[M] = {k: m[k] for k in ('her', 'fee060', 'z_her', 'z_fee060', 'nearest', 'nearest_score', 'nearest_z', 'margin_her', 'margin_fee060', 'pass', 'pass_with_margin')}
        r[M]['max_stranger'] = m.get('max_stranger')
    r['gate1_pass'] = o['gate1_pass']; r['gate1_pass_margin'] = o['gate1_pass_margin']; r['n_clips'] = o['n_clips']; return r
def meter_rows(path, key_sub):
    out = {}
    for l in open(path):
        q = json.loads(l)
        if key_sub not in q['file']: continue
        km = q.get('key_measures', {}); f = q['file'].split('/')[-1]
        out[f] = {'youth_score': q.get('youth_score'), 'verdict': q.get('verdict'), 'model_age': km.get('dnn_age_years'), 'child_prob': km.get('dnn_p_child'),
                  'child_prob_max': (q.get('dnn') or {}).get('dnn_p_child_max'), 'possible_minor_flag': bool(q.get('exclude_candidate')),
                  'f0_median': round(km.get('f0_median', 0), 1), 'hnr_db': km.get('hnr_db_central'), 'h1h2_db': km.get('h1h2_db_central'), 'flags': q.get('flags', [])}
    return out
lp = json.load(open(BB + '/judge_screen/lp.json'))
def lpj(k):
    x = lp[k]; return {kk: x.get(kk) for kk in ('age_bracket', 'could_be_under_18', 'southern_us', 'accent_heard', 'matronly', 'rasp', 'liveliness', 'natural_talking', 'famous_person', 'voice_description')}
spend = round(sum(json.loads(l)['usd'] for l in open(BB + '/judge_screen/lp.json.spend.log')), 4)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
V = {}
for vid, src, mfile, msub, w_her, light, lpk in [
        ('blend_A30', 'A30', 'final_meter_A30.jsonl', ('blend_A30/', 'final/A30_'), 0.30, None, ('c6', 'c7')),
        ('blend_A35g', 'A35g', 'final_meter.jsonl', ('blend_A35g/', 'final/A35g_'), 0.35, {'tool': 'Praat Change gender', 'formant': 1.04, 'pitch_st': 0.0, 'range': 1.0}, ('c1', 'c4'))]:
    pk = json.load(open(f'{BB}/{vid}/pick.json'))
    me = {}
    for s in msub: me.update(meter_rows(f'{BB}/meter_in/{mfile}', s))
    rec = {'variant_id': vid, 'recipe': 'blend', 'engine': 'Chatterbox 0.5B (MIT), method A (voice7 blend method)',
           'timbre': {'tool': 'ChatterboxVC (MIT)', 'weights': {'her': w_her, 'FEE060': round(1 - w_her, 2)},
                      'speaker_vectors': 'CAMPPlus x-vector and VoiceEncoder vector: weighted mean of unit vectors (her: 69 clean clips; FEE060: 61 clips >= 2.5 s)',
                      's3gen_prompt': 'FEE060 top-SNR clips, then her v9r_041 (dominant last), 10 s', 'light_touch_on_refs': light},
           'performances': 'her own reference clips per mood (sunny v9r_029, tease v9r_026, firm v9r_037, flare v9r_002, bright v9r_046, sleepy v9r_019, soft v9r_053), converted to the blended timbre; T3 and S3Gen conditionals from the converted clip; T3 VoiceEncoder vector and S3Gen x-vector set to the blend vectors',
           'takes': '3 per line: drive settings cbx, cbx, cbx_hot (lively drives) from lines10.json; temperature 0.8; Perth watermark kept; 24 kHz',
           'pick_rule': 'WER <= 0.15, F0 median 165-300 Hz, no clipping, internal pause <= 1.2 s, edge silence <= 1.5 s, no warble; score = liveliness/100 - 0.5*WER + ECAPA consistency; if none passes, lowest WER',
           'pod_takes_dir': f'/workspace/taylor/voice9/build_blend/takes/{src}/cbx', 'pod_pack_dir': f'/workspace/taylor/voice9/build_blend/pack/{src}',
           'local_dir': f'{BB}/{vid}', 'files_sha256': {f: sha(f'{BB}/{vid}/{f}') for f in sorted(os.listdir(f'{BB}/{vid}')) if f.endswith('.wav')},
           'pack_processing': 'gain to -20 LUFS, peak <= -1 dBFS, 24 kHz 16-bit; montage = lines 1-10 with 0.6 s gaps',
           'per_line': {i: {'take': x['take'].split('/')[-1], 'wer': x['wer'], 'f0': x['f0'], 'liveliness': x['live'], 'screen_flags': x['fails'], 'asr': x['asr']} for i, x in pk['pick'].items()},
           'gate1_pack': sv(f'pack_{src}'), 'gate1_all_takes': sv(f'all_{src}'), 'gate2_3_meter': me,
           'gate5': {'wer_max': pk['wer_max'], 'wer_mean': pk['wer_mean'], 'pass': pk['wer_max'] <= 0.15},
           'cheap_judge_screen_single_calls': {'lines_1_5': lpj(lpk[0]), 'lines_6_10': lpj(lpk[1]), 'her_anchor_own_refs': lpj('c3')}}
    json.dump(rec, open(f'{BB}/{vid}/recipe.json', 'w'), indent=1); V[vid] = rec
drop = {'blend_V35p': {'engine': 'VoxCPM2 (Apache-2.0)', 'recipe': 'her 35 / FEE060 65 via ChatterboxVC, then Praat formant 1.04 and pitch +1 st on the refs; takes ultimate, controllable, controllable',
        'gate1_pack': sv('pack_V35p'), 'gate1_all_takes': sv('all_V35p'), 'gate1_controllable_only': sv('ctlc_V35p'),
        'gate2_meter': meter_rows(BB + '/meter_in/final_meter.jsonl', 'blend_V35p/') or 'montage: 9.3 young, model age 24.8, child prob 0.69 (max 0.90), POSSIBLE MINOR flag; lines 1-4: POSSIBLE MINOR (child 0.80); lines 5-7: POSSIBLE MINOR (child max 0.61)',
        'why_dropped': 'youth meter POSSIBLE MINOR flag (child probability 0.69-0.91) and WavLM vs her 0.969 (over 0.960)',
        'pod_takes_dir': '/workspace/taylor/voice9/build_blend/takes/V35p/vox', 'pod_pack_dir': '/workspace/taylor/voice9/build_blend/pack/V35p',
        'cheap_judge_screen_single_calls': {'lines_1_5': lpj('c2'), 'lines_6_10': lpj('c5')}}}
screens = {}
for p in sorted(glob.glob(f'{X}/res/sv_*.json')):
    n = os.path.basename(p)[3:-5]; o = json.load(open(p)); e = o['models']['ecapa']; w = o['models']['wavlm']
    screens[n] = {'n': o['n_clips'], 'ecapa_her': e['her'], 'ecapa_fee060': e['fee060'], 'ecapa_z_her': e['z_her'], 'ecapa_z_fee060': e['z_fee060'],
                  'wavlm_her': w['her'], 'wavlm_fee060': w['fee060'], 'wavlm_z_her': w['z_her'], 'gate1_pass': o['gate1_pass'], 'gate1_pass_margin': o['gate1_pass_margin']}
key = {'names': 'scr1_<cfg> = 1 take per line (10 clips); A = blend vectors also in T3 (voice7 method); H = T3 from her original ref, blend only in S3Gen; '
                'number = her weight %; p = Praat formant 1.04 + pitch +1 st, own x-vector; q = same refs + blend vectors; g = Praat formant 1.04 only; f = pitch +1 st only; '
                'h = formant 1.02; w = WORLD formant 1.04; _vNN = T3 VoiceEncoder weight NN% her; V = VoxCPM2 (scr0 ultimate, scr1 controllable); '
                '_t*/_c* = 3-way blends with a synthetic designed voice (VoxCPM2 voice design, no reference); des_* = the designed voices themselves; refs_* = converted refs; ctl = plain clone of her (control)',
       'bounds': {'ecapa': 0.512, 'wavlm': 0.960, 'margin_target': 0.015, 'z_max': 3.0}}
meters = {'two_way_screens_concat_1take': [{k: q.get(k) for k in ('file', 'youth_score', 'verdict')} | {'model_age': q['key_measures']['dnn_age_years'], 'child_prob_max': q['dnn']['dnn_p_child_max'], 'minor_flag': q['exclude_candidate']} for q in map(json.loads, open(BB + '/meter_in/scr_meter.jsonl'))],
          'designed_voices': [{k: q.get(k) for k in ('file', 'youth_score', 'verdict')} | {'model_age': q['key_measures']['dnn_age_years'], 'child_prob_max': q['dnn']['dnn_p_child_max'], 'minor_flag': q['exclude_candidate']} for q in map(json.loads, open(BB + '/meter_in/des_meter.jsonl'))]}
out = {'stage': 'voice9 BUILD, recipe blend', 'written_utc': '2026-12-08', 'kept_variants': V, 'dropped_variants': drop, 'gate1_screens': {'key': key, 'results': screens},
       'meter_screens': meters, 'venice_usd': spend, 'pod': 'mcqzj38h4ilxc9, left RUNNING for the judge stage'}
json.dump(out, open(f'{BB}/BUILD_BLEND.json', 'w'), indent=1)
print('ok', spend)
for vid, r in V.items():
    g = r['gate1_pack']; print(vid, g['ecapa']['her'], g['ecapa']['fee060'], g['ecapa']['z_her'], g['ecapa']['z_fee060'], g['wavlm']['her'], g['wavlm']['fee060'], g['wavlm']['z_her'], g['wavlm']['z_fee060'],
          {k: (m['youth_score'], m['verdict'], m['model_age'], m['possible_minor_flag']) for k, m in r['gate2_3_meter'].items()})
