"""write_results.py: variant.json per built variant + RESULTS.json for the voice11 build stage, recipe "lowher" (local).
Neutral engine names only ("speech engine 2"); measuring tools are named as in the task's gates."""
import json, os, glob, statistics
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice11/build_lowher'
PODB = '/workspace/taylor/voice11/build_lowher'
EV = {}
for n in ('full2', 'full3'): EV.update(json.load(open(f'{B}/res/eval_{n}.json'))['sets'])
PK = {}
for n in ('picked2', 'picked3'):
    d = json.load(open(f'{B}/res/eval_{n}.json')); PK.update(d['sets']); GREF = d['gender_read_reference']
MT = {}
for n in ('meter_full2.jsonl', 'meter_full3.jsonl'):
    for l in open(f'{B}/res/{n}'):
        x = json.loads(l); dn = x.get('dnn') or {}; p = x['file']
        MT.setdefault(p.split('/')[-2], {})[os.path.basename(p)] = {
            'youth_score': x['youth_score'], 'verdict': x['verdict'], 'model_age': dn.get('dnn_age_years'),
            'child_prob_max': dn.get('dnn_p_child_max'), 'p_female': dn.get('dnn_p_female'),
            'minor_flag': any('MINOR' in f for f in x.get('flags', []))}


def screen(n):
    r = json.load(open(f'{B}/judge/screen{n}.json')); ub = json.load(open(f'{B}/judge/unblind{n}.json')); o = {}
    for k, v in r.items():
        if 'error' in v: continue
        o.setdefault(ub[k.split('|')[0]], []).append(v)
    return o


SC = {}
for n in (1, 2, 3, 4):
    for name, calls in screen(n).items(): SC.setdefault(name, {'calls': [], 'excerpt': None})['calls'] += calls
SPEND = 0.0
for f in glob.glob(f'{B}/judge/screen*.json.spend.log'):
    SPEND += sum(json.loads(l)['usd'] for l in open(f) if l.strip())

N1 = 'a low, husky, slightly gravelly adult voice, relaxed Southern drawl'
N2 = 'a low, husky, androgynous adult voice, relaxed Southern drawl'
N3 = "a husky, gravelly-voiced man in his thirties, low and relaxed, Southern drawl"
N4 = 'a deep, husky, gravelly adult voice, relaxed Southern drawl'
REF = "her 10 mood-matched low/husky reference clips (one per line, chosen from her 20 engine refs by mood and by the prep's low/husky rank)"
V = {
 'lhC2_q3f97': dict(kept=True, note=N2, refs='pitch -5 st, formants x0.86', post='pitch -3 st, formants x0.97', src='p5f86/vox_fullC2'),
 'lhC3_q3f97': dict(kept=True, note=N3, refs='pitch -5 st, formants x0.89', post='pitch -3 st, formants x0.97', src='p5f89/vox_fullC3'),
 'lhC_q3f94': dict(kept=True, note=N1, refs='pitch -5 st, formants x0.89', post='pitch -3 st, formants x0.94', src='p5f89/vox_fullC'),
 'lhC_q3f97': dict(kept=False, note=N1, refs='pitch -5 st, formants x0.89', post='pitch -3 st, formants x0.97', src='p5f89/vox_fullC'),
 'lhC_q2f94': dict(kept=False, note=N1, refs='pitch -5 st, formants x0.89', post='pitch -2 st, formants x0.94', src='p5f89/vox_fullC'),
 'lhC2_q2f97': dict(kept=False, note=N2, refs='pitch -5 st, formants x0.86', post='pitch -2 st, formants x0.97', src='p5f86/vox_fullC2'),
 'lhC4_q3f97': dict(kept=False, note=N4, refs='pitch -5 st, formants x0.89', post='pitch -3 st, formants x0.97', src='p5f89/vox_fullC4'),
 'lh_s5f86': dict(kept=False, note=None, refs='pitch -2 st, formants x0.95', post='pitch -3 st, formants x0.905 (total -5 st, x0.86)', src='lite/vox_full'),
}
variants = []
for vid, v in V.items():
    pk = PK[f'{vid}_picked10']; al = EV[f'{vid}_all']; e, w = pk['models']['ecapa'], pk['models']['wavlm']
    d = f'{B}/{vid}' if v['kept'] else f'{B}/dropped/{vid}'
    mt = MT.get(vid, {}); mm = mt.get('montage_all10.wav', {})
    g1 = bool(pk['gate1_pass']); g1all = bool(al['gate1_pass'])
    g2m = bool(mt) and not any(x['minor_flag'] for x in mt.values()) and (mm.get('model_age') or 0) >= 20
    lines = {c['file'].split('/')[-1]: c for c in pk['clips']}
    f0_line_medians = [c['f0_median'] for c in pk['clips']]
    f0med = round(statistics.median(f0_line_medians), 1)
    g5 = 120 <= f0med <= 165
    wer = {str(int(c['file'].split('/l')[-1].split('_')[0]) + 1): c['wer'] for c in pk['clips']}
    wmax = max(wer.values()); g7 = all(x <= 0.15 for x in wer.values())
    calls = SC.get(vid, {}).get('calls', [])
    cs = None
    if calls:
        cs = {'n_calls': len(calls), 'gender_read': [c['gender_read'] for c in calls], 'bet': [c['bet'] for c in calls],
              'sure': [c['sure'] for c in calls], 'sure_mean': round(statistics.mean(c['sure'] for c in calls), 2),
              'could_be_teenager_yes': sum(str(c['could_be_teenager']).lower().startswith('y') for c in calls),
              'one_line': [c['one_line'] for c in calls],
              'excerpt': 'screen_excerpt.wav: his lines 1, 4, 5, 10 (first 30 s), 16 kHz mono to the judge model, 3 independent blind calls'}
    change = ((f"WORLD on {REF}: {v['refs']} (pitch range kept); speech engine 2 controllable clone with that clip as the voice "
               f"reference and the style note \"({v['note']})\" (no prompt continuation, so less of her melody carries over); then WORLD "
               f"on the engine output: {v['post']}. cfg 2.0, 10 steps, 3 takes per line, best take per line by WER, then median F0 "
               f"140-160 Hz, then naturalness estimate.") if v['note'] else
              (f"Split, as round 10's C: WORLD on {REF}: {v['refs']}; speech engine 2 continuation clone (her cadence carries over); "
               f"then WORLD on the output: {v['post']}. 3 takes per line, same pick rule."))
    rec = {'id': vid, 'kept_for_judge': v['kept'], 'recipe': 'lowher',
           'engine': 'speech engine 2 (controllable clone + style note)' if v['note'] else 'speech engine 2 (continuation clone)',
           'change_applied': change, 'style_note': v['note'],
           'pod_takes': f"{PODB}/takes/{vid}/{v['src'].split('/')[1]}", 'pod_engine_takes_before_output_world': f"{PODB}/takes/{v['src']}",
           'pod_pack': f'{PODB}/pack/{vid}', 'local_dir': d,
           'files': sorted(os.path.basename(p) for p in glob.glob(f'{d}/*.wav')),
           'gate1_distinct_vs_her_picked10': {
               'ecapa_her': e['her_mean_k10'], 'ecapa_her_z_strangers_only': e['her_z_strangers_only'],
               'ecapa_nearest_person': e['nearest_person'], 'ecapa_nearest_stranger': [e['nearest_stranger'], e['nearest_stranger_mean_k10'], e['nearest_stranger_z']],
               'wavlm_her': w['her_mean_k10'], 'wavlm_her_z_strangers_only': w['her_z_strangers_only'], 'wavlm_nearest_person': w['nearest_person'],
               'bounds': {'ecapa': 0.512, 'wavlm': 0.960, 'z': 3.0}, 'method': '10-clip centroid vs 10-clip centroid, 200 random draws; z over the 57 strangers only (38 women, 19 men)',
               'pass': g1},
           'gate1_distinct_vs_her_all30': {'ecapa_her': al['models']['ecapa']['her_mean_k10'], 'ecapa_her_z_strangers_only': al['models']['ecapa']['her_z_strangers_only'],
                                           'wavlm_her': al['models']['wavlm']['her_mean_k10'], 'wavlm_her_z_strangers_only': al['models']['wavlm']['her_z_strangers_only'], 'pass': g1all},
           'partner': 'none used (her voice only); p345 similarity for information only: ECAPA %.3f, WavLM %.3f' % (e['partner_mean_k10'], w['partner_mean_k10']),
           'gate2_meter': {'montage': mm, 'per_line': {k: x for k, x in mt.items() if k != 'montage_all10.wav'}, 'pass_meter': g2m,
                           'rule': 'no POSSIBLE MINOR flag on any line or the montage (the meter flags a file when any 8 s chunk has child prob > 0.30), montage model age >= 20'},
           'gate5_f0': {'median_of_line_medians_hz': f0med, 'mean_of_picked_hz': pk['summary']['f0_mean'], 'line_medians': f0_line_medians,
                        'lines_outside_120_165': [int(c['file'].split('/l')[-1].split('_')[0]) + 1 for c in pk['clips'] if not 120 <= c['f0_median'] <= 165],
                        'pass_120_165': g5, 'hnr_db_mean': pk['summary']['hnr_db']},
           'gate7_wer': {'wer_max': wmax, 'per_line': dict(sorted(wer.items(), key=lambda t: int(t[0]))), 'pass': g7},
           'cheap_venice_screen': cs,
           'quality_estimates_picked10': {'no_ref_pesq_est': pk['summary']['sq_pesq'], 'no_ref_stoi_est': pk['summary']['sq_stoi'],
                                          'warble_p95_st': pk['summary']['warble_p95'], 'f0_range_st_mean_per_line': pk['summary']['f0_range_st']},
           'ecapa_gender_axis': {'value': pk['gender_read_ecapa'], 'reference': GREF},
           'passes_measured_gates': bool(g1 and g2m and g5 and g7)}
    fails = [n for n, ok in (('1 distinct', g1), ('2 meter', g2m), ('5 F0', g5), ('7 WER', g7)) if not ok]
    scr = ''
    if cs:
        ct = cs['gender_read'].count("can't tell")
        scr = (f"cheap screen: {cs['gender_read'].count('woman')} woman / {cs['gender_read'].count('man')} man / {ct} can't tell of {cs['n_calls']}, "
               f"bets W{cs['bet'].count('woman')}-M{cs['bet'].count('man')}, sure mean {cs['sure_mean']}, could be a teenager {cs['could_be_teenager_yes']}/{cs['n_calls']}")
    rec['verdict'] = (('passes the measured gates (1, 2 meter, 5 F0, 7 WER)' if not fails else 'FAILS measured gate(s): ' + ', '.join(fails)) +
                      ('; ' + scr if scr else '; no cheap screen (dropped before screening)'))
    if v['kept'] or os.path.isdir(d): json.dump(rec, open(f'{d}/variant.json', 'w'), indent=1)
    variants.append(rec)

ST = json.load(open(f'{B}/res/SCREEN_TABLE.json'))
out = {'stage': 'voice11 BUILD, recipe lowher (her voice only, gentler than round 10 C, plus gruff texture)',
       'pod': '8qzmd1xtpmuebs (taylor-voice-4), left RUNNING as instructed', 'pod_dir': PODB,
       'kept_variants': [v['id'] for v in variants if v['kept_for_judge']],
       'dropped_variants': [v['id'] for v in variants if not v['kept_for_judge']],
       'variants': {v['id']: v for v in variants},
       'screen_table': ST, 'screen_table_note': 'lines 1, 5, 9 x 2 takes per point; z = her ECAPA outlier z over the 57 strangers; meter on a 6-take montage',
       'venice_screen_calls': {k: v['calls'] for k, v in SC.items()},
       'venice_spend_usd_this_stage': round(SPEND, 4), 'venice_cap_for_recipe_usd': 0.4,
       'source': 'her clean dataset (voice9/data, CC BY, Everyday Superhumans podcast 2016, Internet Archive); refs only, no source audio in any take'}
json.dump(out, open(f'{B}/RESULTS.json', 'w'), indent=1, ensure_ascii=False)
for v in variants:
    print(v['id'], 'kept' if v['kept_for_judge'] else 'dropped', '|', v['verdict'])
    g = v['gate1_distinct_vs_her_picked10']
    print('   ECAPA', g['ecapa_her'], 'z', g['ecapa_her_z_strangers_only'], 'WavLM', g['wavlm_her'], 'z', g['wavlm_her_z_strangers_only'], 'nn', g['ecapa_nearest_person'],
          '| F0', v['gate5_f0']['median_of_line_medians_hz'], '| meter age', v['gate2_meter']['montage'].get('model_age'), 'flag', v['gate2_meter']['montage'].get('minor_flag'),
          '| WER', v['gate7_wer']['wer_max'])
print('spend', round(SPEND, 4))
