import json, time, sys, shutil, os
S = sys.argv[1]
now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
# 1. husky list: final
H = json.load(open(f'{S}/prep/her_low_husky_clips.json'))
top = H['top_gruff_refs_combined']
H = {'status': f'FINAL ({now}): all 69 of her dataset clips measured on the pod (voice9/data/wavs, help venv, python -I); the 20 engine refs are kept under refs20.',
     'summary': ('Her set medians: F0 200 Hz, low-register (<150 Hz) share 7 %, fry-like share 6 %, HNR 13.0 dB, CPPS 10.6 dB. '
                 'Best gruff references (combined low + fry + husky): ' + ', '.join(f"{r['id']} ({r['f0_median']} Hz, fry {r['fry_frac']}, HNR {r['hnr_db']})" for r in top[:6]) +
                 '. Of these, only v9s_068 (inside ref v9r_052), v9s_056 (v9r_044) and v9s_042 (v9r_033) sit inside the 20 engine refs; '
                 'the top three (v9s_039, v9s_069, v9s_012) are short dataset clips (2.5-3.6 s) and need joining into a longer prompt. '
                 'Among the 20 refs, the gruffest are v9r_044, v9r_052, v9r_033, then v9r_053, v9r_054, v9r_041. None of her clips is low overall (every median 186-206 Hz); the gruffness is in moments (creak and breathy phrase ends).'),
     **{k: v for k, v in H.items() if k not in ('status', 'summary')}}
json.dump(H, open(f'{S}/prep/her_low_husky_clips.json', 'w'), indent=1, ensure_ascii=False)
# 2. A recipe: re-render confirmed
A = json.load(open(f'{S}/prep/A_recipe.json'))
C = json.load(open(f'{S}/pulled/check11.json'))
rr = C['A_rerender']['takes']
A['rerender_confirmed'] = {
 'when_utc': '2026-12-08T18:27Z', 'pod': '8qzmd1xtpmuebs (taylor-voice-4), fresh installs: speech engine 2.0.3, torch 2.8.0+cu128',
 'verdict': 'YES: A re-renders from the stored round-10 inputs. All recipe fields (seed, reference, reference text, line text, cfg 2.0, 10 steps) match the round-10 take metadata. Line 10 (l9_t0) came out bit-identical; line 1 (l0_t1) is a near-identical take (GPU nondeterminism), same voice.',
 'takes': {k: {f: t.get(f) for f in ('drive', 'reference', 'seed', 'bit_identical', 'dur_new', 'dur_round10', 'ecapa_new_vs_round10', 'wavlm_new_vs_round10', 'f0_new', 'f0_round10', 'recipe_matches_round10_meta', 'out')} for k, t in rr.items()},
 'artefacts_on_volume': {k: C['A_artefacts'][k] for k in ('refs_m50', 'refs_m50f5', 'm50f5_meta', 'vectors_pt', 'prompt_p_hi_w20', 'takes_Vum50f5', 'takes_meta', 'scripts', 'm50f5_meta_summary')},
 'how': 'sh /workspace/taylor/voice11/inst/run11.sh vox -I tools/rerender_a.py (writes /workspace/taylor/voice11/a_check/); check: run11.sh help -I tools/check11.py'}
json.dump(A, open(f'{S}/prep/A_recipe.json', 'w'), indent=1, ensure_ascii=False)
# 3. PREP.json
if not os.path.exists(f'{S}/PREP_attempt1_blocked.json'):
    shutil.copy(f'{S}/PREP.json', f'{S}/PREP_attempt1_blocked.json')
sm = {k: json.load(open(f'{S}/pulled/smoke_res_{k}.json')) for k in ('cbx', 'vox', 'help')}
P = {'stage': 'voice11 PREP (second attempt, pod up)', 'written_utc': now, 'result': 'DONE. Pod left RUNNING.',
     'pod': {'id': '8qzmd1xtpmuebs', 'name': 'taylor-voice-4', 'gpu': 'RTX PRO 6000 Blackwell Server Edition (96 GB)', 'status_at_end': 'RUNNING', 'cost_per_hr_usd': 2.69,
             'exec_ok_from': '18:22 UTC', 'note': 'exec-only (podio.py); no other pod touched or started'},
     'installs': {'base': 'BASE-DONE 18:23:00', 'dl': 'INSTALL-DONE 18:23:04', 'vox (speech engine 2)': 'INSTALL-DONE ~18:24:2x', 'help (Whisper large-v3, ECAPA, WavLM-SV, Praat, pyworld)': 'INSTALL-DONE 18:24:30', 'cbx (speech engine 1 + voice-conversion engine)': 'INSTALL-DONE 18:24:40',
                  'run11.sh': '/workspace/taylor/voice11/inst/run11.sh (envs cbx|vox|help|dl; ming/z3 not installed this round)', 'install_scripts': '/workspace/taylor/voice11/inst/inst_*.sh (round-10 scripts, env path switched to env11.sh)'},
     'smoke': {'speech_engine_1': {k: {'ok': v['ok'], 'gen_s': v.get('gen_s')} for k, v in sm['cbx']['cases'].items()},
               'speech_engine_2': {k: {'ok': v['ok'], 'gen_s': v.get('gen_s')} for k, v in sm['vox']['cases'].items()},
               'helper': {'wer_per_output': {k: v['wer'] for k, v in sm['help']['outputs'].items()}, 'pyworld_roundtrip_ok': sm['help']['pyworld_roundtrip_ok'],
                          'vc_output_vs_target': {k: sm['help']['outputs']['cbx_vc.wav'].get(k) for k in ('ecapa_vc_target', 'wavlm_vc_target', 'f0_median', 'f0_median_target')}},
               'line': sm['help']['line']},
     'integrity': {'her_dataset': C['her_dataset'], 'her_refs': C['her_refs'], 'partner_p345_ok': C['partner_p345']['ok'],
                   'strangers': {'composition': C['strangers']['STRANGERS.json'].get('composition', {}).get('n_strangers'), 'women': 38, 'men': 19,
                                 'emb_cache': C['strangers']['emb_cache.npz'].get('shapes')}, 'full': f'{S}/pulled/check11.json'},
     'her_low_husky_clips': f'{S}/prep/her_low_husky_clips.json',
     'A_recipe': f'{S}/prep/A_recipe.json',
     'partner2': {'speaker': 'p301 (23, F, American, North Carolina; VCTK 0.92, CC BY 4.0)', 'provenance': f'{S}/partner2/PROVENANCE.json', 'pod_dir': '/workspace/taylor/voice11/partner2 (10 clips + 411 sentences, 24 kHz)',
                  'caution': 'lowest-pitched candidate (~170 Hz) but only mildly husky; youth meter model age 19.2-20.8 (no minor flag): sounds young, keep weight low and meter every blend using her'},
     'test_lines': {'local': f'{S}/lines10_him.json', 'pod': '/workspace/taylor/voice11/lines10_him.json', 'sha256': 'd6e1e05f6ba45671a2ea99e546dd4f19f4f472da639a3a64aba5cd84f31968b9 (both, = round 10)'},
     'venice_spend_usd': 0.0, 'previous_attempt': f'{S}/PREP_attempt1_blocked.json'}
json.dump(P, open(f'{S}/PREP.json', 'w'), indent=1, ensure_ascii=False)
print('written')
