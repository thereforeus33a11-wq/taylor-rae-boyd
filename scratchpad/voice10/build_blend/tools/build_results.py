"""Assemble voice10 build_blend RESULTS.json (local) from pod result JSONs, meter runs and the blind screen."""
import json, os, hashlib, collections
D = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/build_blend'
R = f'{D}/res/pod_res'
J = lambda p: json.load(open(p))
def sv(name):
    p = f'{R}/sv_{name}.json'
    if not os.path.exists(p): return None
    o = J(p); e, w = o['models']['ecapa'], o['models']['wavlm']
    return {'set': name, 'n_clips': o['n_clips'], 'ecapa_her': e['her'], 'ecapa_z_her': e['z_her'], 'ecapa_partner': e['partner'], 'ecapa_z_partner': e['z_partner'],
            'ecapa_nearest': [e['nearest'], e['nearest_score'], e['nearest_z']], 'ecapa_nearest_stranger': e['nearest_stranger'],
            'wavlm_her': w['her'], 'wavlm_z_her': w['z_her'], 'wavlm_partner': w['partner'], 'wavlm_z_partner': w['z_partner'],
            'wavlm_nearest': [w['nearest'], w['nearest_score'], w['nearest_z']], 'wavlm_nearest_stranger': w['nearest_stranger'],
            'strangers_mean_sd': {'ecapa': [e['strangers_mean'], e['strangers_sd']], 'wavlm': [w['strangers_mean'], w['strangers_sd']]},
            'pass': o['gate1_pass']}
def pick(name):
    p = f'{R}/pick_{name}.json'
    if not os.path.exists(p): return None
    o = J(p)
    return {'wer_max': o['wer_max'], 'wer_mean': o['wer_mean'], 'f0_median_of_lines': o['f0_median_of_lines'], 'f0_mean_of_lines': o.get('f0_mean_of_lines'),
            'lines_f0_in_band': o.get('lines_f0_in_band'), 'band': o.get('f0_band_hz'), 'liveliness_mean': o['live_mean'], 'lines_failing': o['lines_failing'],
            'per_line': {i: {'take': x['take'].split('/')[-1], 'wer': x['wer'], 'f0': x['f0'], 'asr': x['asr'], 'fails': x['fails']} for i, x in o['pick'].items()}}
meter = {}
for f in ('meter_kept.jsonl', 'meter_final.jsonl', 'meter_diag.jsonl'):
    for l in open(f'{D}/res/{f}'):
        d = json.loads(l); k = d['key_measures']; n = d['dnn']
        meter[f + ':' + '/'.join(d['file'].split('/')[-2:])] = {'youth_score': d['youth_score'], 'verdict': d['verdict'], 'model_age': k.get('dnn_age_years'),
            'p_female': n.get('dnn_p_female'), 'p_child_median': n.get('dnn_p_child'), 'p_child_max': n.get('dnn_p_child_max'),
            'possible_minor_flag': d['exclude_candidate'], 'f0_median': k.get('f0_median'), 'hnr_db_central': k.get('hnr_db_central'), 'flags': d['flags']}
f0m = {}
for l in os.popen(f'cat {D}/res/f0_montage.jsonl 2>/dev/null'):
    d = json.loads(l); f0m[d['file'].split('/')[-2]] = d
scr = J(f'{D}/judge_screen/screen.json'); m1 = J(f'{D}/judge_screen/blind_map.json'); m2 = J(f'{D}/judge_screen/r2_blind_map.json')
screens = collections.defaultdict(list)
for k, x in scr.items():
    bid, rep = k.split('|'); mm = m1.get(bid) or m2.get(bid); rnd = 'first_pick' if bid in m1 else 'man_leaning_pick'
    screens[mm['variant']].append({'round': rnd, 'segment': {'a': 'lines 1-4', 'b': 'lines 6-9'}[mm['segment']], 'blind_id': bid, 'rep': int(rep),
                                   'gender_read': x.get('gender_read'), 'could_be_teenage_boy': x.get('could_be_teenage_boy'), 'one_line': x.get('one_line')})
def scr_sum(v, rnd=None):
    xs = [s for s in screens.get(v, []) if rnd is None or s['round'] == rnd]
    out = {}
    for seg in ('lines 1-4', 'lines 6-9'):
        ys = [s for s in xs if s['segment'] == seg]
        if not ys: continue
        out[seg] = {'gender': dict(collections.Counter(s['gender_read'] for s in ys)), 'teen_yes': sum(str(s['could_be_teenage_boy']).lower().startswith('y') for s in ys), 'n': len(ys)}
    return out
spend = sum(json.loads(l)['usd'] for l in open(f'{D}/judge_screen/screen.json.spend.log') if l.strip())
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def files(vid): return {f: sha(f'{D}/{vid}/{f}') for f in sorted(os.listdir(f'{D}/{vid}')) if f.endswith('.wav')}
COMMON = {'source': 'her 20 clean mood references (voice9/data/refs, CC BY), her performances kept',
          'partner': 'VCTK 0.92 p345 (22, M, American, Florida; CC BY 4.0), 120 read sentences for his speaker vectors; S3Gen prompt = his 12 highest-pitched read sentences joined to 10 s',
          'vc': 'ChatterboxVC (MIT): S3 tokens of her performance -> S3Gen with a partner-only prompt and x-vector = weighted mean of her and his unit CAMPPlus x-vectors; T3 VoiceEncoder blend likewise',
          'prompt_touch': 'light WORLD pitch touch +2 st on the partner prompt audio (spectral envelope unchanged); it moved the converted register only about +0.7 st'}
kept = {
 'blend_vox50': {'pod': 'Vum50u5', 'pick_name': 'Vum50u5lo', 'refs': 'm50u5', 'w': [0.5, 0.5], 'engine': 'VoxCPM2 (Apache-2.0), ultimate clone (prompt continuation of the blended reference: her cadence and inflection carry over), cfg 2.0, 10 steps',
                 'ref_touch': 'WORLD on the converted references: formants x1.05 (up), pitch +2 st, aperiodicity and range unchanged'},
 'blend_cbx40': {'pod': 'Nm40u5', 'pick_name': 'Nm40u5lo', 'refs': 'm40u5', 'w': [0.4, 0.6], 'engine': 'Chatterbox 0.5B TTS (MIT), T3 and S3Gen conditioned on the touched converted reference with its own vectors (no pull-back); exaggeration per drive; 3 extra takes with exaggeration capped at 0.7 for lines 4, 8, 9 whose first takes flipped to her register',
                 'ref_touch': 'WORLD on the converted references: formants x1.05 (up), pitch +2 st'},
 'blend_vox50f': {'pod': 'Vum50f5', 'pick_name': 'Vum50f5lo', 'refs': 'm50f5', 'w': [0.5, 0.5], 'engine': 'VoxCPM2 (Apache-2.0), ultimate clone, cfg 2.0, 10 steps',
                  'ref_touch': 'WORLD on the converted references: formants x1.05 (up), no pitch change (deeper than blend_vox50)'},
}
out = {'stage': 'voice10 BUILD, recipe blend', 'written_utc': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip(),
       'pod': 'mcqzj38h4ilxc9 (taylor-voice-3), left RUNNING; pod dirs /workspace/taylor/voice10/build_blend/{scripts,refs_blend,takes,pack,res,logs}',
       'common': COMMON, 'gates_note': 'Gate 1 z is computed over the 57 strangers only (30 men by voice); HER and PARTNER are never in the mean or sd. Bounds ECAPA 0.512, WavLM 0.960, z <= 3 for her and for the partner. Pick: WER <= 0.15 and no defect first, then F0 in band, then naturalness. Kept variants use the man-leaning re-pick (band 105-140 Hz, register guard 150 Hz) after the first blind screen heard the 125-165 Hz picks as a woman or a teenage boy.',
       'venice_usd': round(spend, 4), 'venice_cap_usd': 0.4, 'screen_model_calls': len(scr), 'variants': {}}
for vid, k in kept.items():
    p = pick(k['pick_name'])
    out['variants'][vid] = {'kept_for_judging': True, 'pod_variant': k['pod'], 'refs_cfg': k['refs'], 'weights_her_partner': k['w'], 'engine': k['engine'],
        'change_applied': k['ref_touch'] + '; ' + COMMON['prompt_touch'], 'gate1_pack10': sv('pack_' + k['pick_name']), 'gate1_all_takes': sv('all_' + k['pod']) or sv('all_' + k['pod'] + '_6t'),
        'gate1_refs': sv('refs_' + k['refs']), 'pick': p, 'meter_montage': meter.get(f'meter_kept.jsonl:{vid}/montage.wav'), 'f0_montage': f0m.get(vid),
        'cheap_screen': {'all': scr_sum(vid), 'man_leaning_pick': scr_sum(vid, 'man_leaning_pick'), 'first_pick': scr_sum(vid, 'first_pick'), 'calls': screens.get(vid, [])},
        'local_dir': f'{D}/{vid}', 'files_sha256': files(vid)}
out['variants']['blend_vox50']['first_pick'] = {'pick': pick('Vum50u5'), 'gate1_pack10': sv('pack_Vum50u5'), 'meter_montage': meter.get('meter_final.jsonl:blend_vox50/montage.wav')}
out['variants']['blend_cbx40']['first_pick'] = {'pick': pick('Nm40u5'), 'gate1_pack10': sv('pack_Nm40u5'), 'meter_montage': meter.get('meter_final.jsonl:blend_cbx40/montage.wav')}
dropped = {
 'blend_vox40': {'pod': 'Vum40u5', 'why': 'blind screen: teenage boy (lines 1-4: boy, androgynous leaning male, boy, teen yes 3/3; lines 6-9: teen yes 2/3)', 'gate1_pack10': sv('pack_Vum40u5'), 'pick': pick('Vum40u5'), 'meter_montage': meter.get('meter_final.jsonl:blend_vox40/montage.wav'), 'cheap_screen': scr_sum('blend_vox40')},
 'blend_cbx50': {'pod': 'Nm50u5', 'why': 'register flips: lines 4, 5, 8, 9 at 181-229 Hz (her register); meter hears those lines as an older woman (p_female up to 0.89); superseded by blend_cbx40', 'gate1_pack10': sv('pack_Nm50u5'), 'pick': pick('Nm50u5')},
 'blend_cbxA50': {'pod': 'Am50u5', 'why': 'gate 1 fails: blend vectors as override pull it back toward both (ECAPA z her 3.61, z partner 3.80)', 'gate1_pack10': sv('pack_Am50u5'), 'pick': pick('Am50u5')},
 'blend_vox40f7': {'pod': 'Vum40u7', 'why': 'screened only (formants x1.07, pitch +2 st): passes gate 1 but goes further toward the lighter, boyish timbre the screen already flagged; not rendered for judging', 'gate1_pack10': sv('pack_Vum40u7'), 'pick': pick('Vum40u7')},
 'mixed_prompt_A50_A40_A30': {'pod': 'A50, A40, A30', 'why': 'mixed her+partner S3Gen prompt: output stays in her register (206-227 Hz median) = a woman; A50 ECAPA her 0.713 (z 5.74), A30 0.514 (z 3.80)', 'gate1_A50': sv('A50'), 'gate1_A30': sv('A30'), 'pick': {v: pick(v) for v in ('A50', 'A40', 'A30')}},
 'partner_prompt_no_touch': {'pod': 'Am50, Am70, Vum50, Vcm50, Vum70', 'why': 'gate 1 fails: too close to the partner (ECAPA z partner 3.96-5.66) or to her (Am70 z her 4.56); F0 108-116 Hz', 'gate1': {v: sv(v) for v in ('Am50', 'Am70', 'Vum50', 'Vcm50', 'Vum70')}, 'pick': {v: pick(v) for v in ('Am50', 'Am70', 'Vum50', 'Vcm50', 'Vum70')}},
}
out['dropped_or_screen_only'] = dropped
out['refs_level_gate1'] = {c: sv('refs_' + c) for c in ('b50', 'm50', 'm40', 'm30', 'm60', 'm70', 'm50p20', 'm50u5', 'm50d5', 'm60p20', 'm60u5', 'm40u5', 'm30u5', 'm40u7', 'm50f5')}
out['probe_findings'] = [
 'ChatterboxVC register is bimodal: a partner-only prompt gives his register (~100-106 Hz) whatever the x-vector weight; a prompt holding her audio gives her register (~190 Hz) with blend x-vectors, and flips inside a clip (13-24 % low frames). No intermediate register was found.',
 'A +2 st WORLD pitch touch on the partner prompt moved the converted register only about +0.7 st (102 -> 106 Hz); the same touch on the converted references carries through VoxCPM2 ultimate clone (refs 122 Hz -> lines ~123 Hz).',
 'Partner-only conversions are too close to him (ECAPA z partner 4.4-7.3). A light formant touch x1.05 (up) on the converted references was the smallest change found that brought both her and him under z 3; formants x0.95 (down) moved it toward him (z 6.5).',
 'Chatterbox re-performance with high exaggeration (flare, bright, hot takes) flips some takes back to her register (180-312 Hz); a register guard (F0 <= 170 Hz, later 150) and capped-exaggeration extra takes fixed the picks.']
out['meter_diagnosis'] = {k.split(':', 1)[1]: v for k, v in meter.items() if k.startswith('meter_diag')}
json.dump(out, open(f'{D}/RESULTS.json', 'w'), indent=1, ensure_ascii=False)
for vid, k in kept.items():
    v = out['variants'][vid]
    json.dump({'variant_id': vid, 'recipe': 'blend', **{x: v[x] for x in ('pod_variant', 'refs_cfg', 'weights_her_partner', 'engine', 'change_applied', 'gate1_pack10', 'pick', 'meter_montage', 'f0_montage', 'files_sha256')},
               'common': COMMON, 'attribution': ['Contains audio from "Ashley Fontenot" (2016), an episode of the Everyday Superhumans podcast, https://archive.org/details/AshleyFontenot, licensed CC BY. Modified.',
               'Contains speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified.']},
              open(f'{D}/{vid}/recipe.json', 'w'), indent=1, ensure_ascii=False)
print('written', f'{D}/RESULTS.json', 'spend', round(spend, 4))
for vid in kept: v = out['variants'][vid]; print(vid, json.dumps(v['cheap_screen']['all']))
