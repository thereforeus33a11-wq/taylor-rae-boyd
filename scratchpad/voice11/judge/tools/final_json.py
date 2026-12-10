"""voice11 JUDGE: assemble the final JUDGE.json from JUDGE_draft.json (+ picks, method, statuses). Neutral names only."""
import json, re, datetime
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice11/judge'
d = json.load(open(f'{J}/JUDGE_draft.json'))
d['written_utc'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
d['verdict'] = ('No voice passes every gate (0 eligible of 13 candidates; 9 fully judged, 4 only partly judged because of the '
                'Venice cap). Every fully judged voice fails gate 4 (ambiguous) on sureness: the judges are sure (mean 8.5-9.5 of 10, '
                'limit 6.5) but disagree with each other. Judge 2 bet "man" on every fully judged built half (18 of 18); judges 1 and 3 bet '
                '"woman" on 31 of 36. Only 2 of 54 first answers were "can\'t tell". 8 of 9 also fail gate 3 (2 of 3 judges heard robotic or processed in at least one half).')
d['per_judge_bets_fully_judged_voices'] = {'judge 1': {'man': 3, 'woman': 15}, 'judge 2': {'man': 18}, 'judge 3': {'man': 2, 'woman': 16}, 'cant_tell_first_answers': '2 of 54'}
d['picks'] = [
    {'id': 'MX6', 'eligible': False, 'rank': 1, 'missed': 'gate 4 only: bets 3-3 (OK), but mean sureness 9.5 (limit 6.5) and 0 of 6 said "can\'t tell"',
     'why': 'closest near-miss: the only voice that passes gates 1, 2, 3, 5 and 7; most natural (6.5 of 10); adult (heard ages 22-45, meter 27-31, no flag); 135.9 Hz. But not gruff (low/deep 4.0, gruff 1.8: target missed) and the accent is called put-on by 4 of 6.',
     'listen': f'{S}/voice11/build_mix/MX6/montage.wav'},
    {'id': 'MX8', 'eligible': False, 'rank': 2, 'missed': 'gate 3 (robotic 2/3 and processed 2/3 in both halves) and gate 4 (bets 2-4 OK, sureness 8.67)',
     'why': 'lowest new pitch (130.8 Hz) and second-gruffest (low 4.3, gruff 3.3); nobody heard a teenager (0 of 6); but heard as synthetic.',
     'listen': f'{S}/voice11/build_mix/MX8/montage.wav'},
    {'id': 'r10_C', 'eligible': False, 'rank': 3, 'missed': 'gate 3 (robotic 2/3 and processed 2/3 on lines 1-5) and gate 4 (bets 2-4 OK, sureness 9.17)',
     'why': 'round 10 C baseline: best accent of all (real 3 of 6, Southern 5.7) and natural 6.3; 133.9 Hz; mostly heard as a woman by judges 1 and 3.',
     'listen': f'{S}/voice10/listen/Taylor_him_C_did_not_pass.mp3'},
]
d['also_notable'] = {'lhC2_q3f97': 'same two gates missed as MX8 and r10_C (gate 3: robotic 2/2; gate 4: 2-4, sureness 9.33); the gruffest (3.5) and most Southern (5.8) of the fully judged voices, but judges 1 and 3 heard a woman in all 4 halves (two put her at 52 and 65 on lines 6-10).',
                     'r10_A': 'the only voice with more man bets than woman (4-2; judge 1 said man in both halves), but robotic 2/3 in both halves and its pitch (117.2 Hz) is below the 120 Hz floor of gate 5.'}
inc = {
    'MX2': {'calls': '3 of 6', 'determined': 'FAILS gate 2 regardless: the youth meter flags its lines 6-10 clip as a possible minor (child probability up to 0.59 in one stretch).'},
    'MX3': {'calls': '0 of 6', 'determined': 'measured gates pass (distinct: partner-1 outlier score 2.98/2.95/3.00 on the three seeds, right at the limit of 3; meter no flag; 131.3 Hz; words 0.08). Not judged by listeners.'},
    'lhC2_q2f97': {'calls': '3 of 6', 'determined': 'measured gates pass; listener gates undetermined (partial: woman 2 of 3 bets, sureness 6/10/10, robotic 2 of 2 on lines 1-5).'},
    'lhC_q2f94': {'calls': '2 of 6', 'determined': 'measured gates pass; listener gates undetermined (partial: woman 2 of 2, sureness 9.5).'},
}
for v, x in inc.items():
    d['voices'][v]['status'] = 'NOT FULLY JUDGED (Venice cap): ' + x['determined']
    d['rows'][v]['status'] = d['voices'][v]['status']
d['not_fully_judged_detail'] = inc
d['candidates'] = {
    'baselines': {'r10_A': 'round 10 A (her performance re-voiced, half her / half partner 1, formants +5%)', 'r10_C': 'round 10 C (her voice alone, -7 st, formants -14%)'},
    'lowher (her voice only)': ['lhC2_q3f97', 'lhC3_q3f97', 'lhC_q3f94', 'lhC4_q3f97', 'lhC_q2f94', 'lhC2_q2f97'],
    'mix (her + partner 1 + partner 2)': ['MX6', 'MX7', 'MX8', 'MX2', 'MX3'],
    'not candidates': 'MX1 (fails gate 1 for builder), MX4/MX5 and lhC_q3f97/lh_s5f86 (meter possible-minor flags at build time)',
    'partners': {'partner 1': 'VCTK p345, M, 22 (round 10)', 'partner 2': 'VCTK p301, F, 23, North Carolina (round 11 prep)'},
}
d['method'] = {
    'files': '130 per-line files: local copies byte-identical to the pod copies (sha256); the 40 judge clips rebuilt on the pod were byte-identical too',
    'gate_1': 'fresh speaker embeddings for every file (two speaker-ID models: check 1 and check 2), 10-clip mean vs 10-clip mean, 200 draws, new seeds 1111/1112/1113; outlier z over 57 strangers only (voice reads: 26 female, 21 male, 10 unclear); her and both partners never in the mean or sd; control: a plain clone of her fails (check 1 0.90, z 8.97)',
    'gate_2_meter': 'youth meter (voice8, same code) on the exact judge clips: all 10 lines, lines 1-5, lines 6-10; local and pod runs agree exactly on the 11 clips both measured; builders\' own runs on the same samples also checked',
    'gate_5_and_7': 'pitch: median of voiced frames per line (10 ms autocorrelation), median over the 10 lines; words: speech recogniser large model, normalised as round 10',
    'listeners': ('3 different AI listening models (judge 1, 2, 3), one call each per clip; clips are lines 1-5 and lines 6-10 of each voice, '
                  'plus her own clip; random names, shuffled, loudness-matched (-23 dB active RMS, 24 kHz); prompt says "one speaker", '
                  'gives no words, no gender, nothing about how the clip was made; one combined question set per call'),
    'questions': ['man / woman / can\'t tell', 'forced bet man or woman', 'sureness 0-10', 'age in years', 'could be a teenager or minor (yes/no)',
                  'boy / girl / no', 'low-deep 0-10', 'gruff-husky 0-10', 'heavy distracting rasp (yes/no)', 'old or elderly (yes/no)',
                  'robotic or synthetic (yes/no)', 'processed or pitch-shifted (yes/no)', 'accent heard', 'Southern 0-10', 'real vs put-on',
                  'naturalness 0-10', 'liveliness 0-10', 'famous person (name or none)', 'one line'],
    'budget_handling': ('the first run was stopped at 0.93 USD when it showed 0.083 USD per voice-half, over budget for all 13; '
                        'the 9 priority voices (both baselines, the builders\' 6 kept voices, and lhC4_q3f97 which needed one call) '
                        'were completed; MX2, MX3, lhC2_q2f97 and lhC_q2f94 stay partly judged'),
}
d['pod'] = {'id': '8qzmd1xtpmuebs', 'name': 'taylor-voice-4', 'left': 'RUNNING (not stopped, as instructed)',
            'work_dir': '/workspace/taylor/voice11/judge', 'my_pod_minutes': 'about 14 (19:27-19:41 UTC: gate 1, pitch, words, youth meter)',
            'approx_cost_usd': 0.63, 'processes_left': 0}
d.pop('meter_files', None)
txt = json.dumps(d, indent=1)
for a, b in (('gemini-3-5-flash', 'judge 1'), ('gemini-4-neon', 'judge 2'), ('gemini-3-1-pro-preview', 'judge 3'),
             ('ecapa', 'idcheck1'), ('wavlm', 'idcheck2'), ('ECAPA', 'ID check 1'), ('WavLM', 'ID check 2'),
             ('Whisper large-v3', 'speech recogniser'), ('Whisper', 'speech recogniser')):
    txt = txt.replace(a, b)
assert not re.search(r'gemini|ecapa|wavlm|whisper', txt, re.I)
open(f'{J}/JUDGE.json', 'w').write(txt)
print('JUDGE.json', len(txt))
