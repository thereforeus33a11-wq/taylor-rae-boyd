"""Compose JUDGE.json (internal workflow file) and JUDGE.md (plain English, for the user) from summary_raw.json.
No model identifiers go into either file (judges are A, B, C; voice-ID checks are check 1 and check 2)."""
import json, hashlib
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice10/judge'
R = json.load(open(f'{J}/summary_raw.json'))
G1 = json.load(open(f'{J}/res/g1.json'))
VARS = ['shift_p7f86', 'shift_post7f86', 'shift_p8f83', 'blend_vox50', 'blend_cbx40', 'blend_vox50f']
MONT = {v: (f'{S}/voice10/build_shift/{v}/montage_all10.wav' if v.startswith('shift') else f'{S}/voice10/build_blend/{v}/montage.wav') for v in VARS}
LINES = {v: ([f'{S}/voice10/build_shift/{v}/l{i:02d}.wav' for i in range(1, 11)] if v.startswith('shift')
             else [f'{S}/voice10/build_blend/{v}/l{i}.wav' for i in range(10)]) for v in VARS}
JUDGE_LABEL = {'gemini-3-5-flash': 'judge A', 'gemini-4-neon': 'judge B', 'gemini-3-1-pro-preview': 'judge C'}
SPEND_TOKENS = R['venice']['usd_this_stage']
BAL_BEFORE, BAL_AFTER = 50.93555349, 49.23030876
SPEND_BAL = round(BAL_BEFORE - BAL_AFTER, 4)
BUILDERS = 0.3309 + 0.3187
CLOSEST = ['blend_cbx40', 'blend_vox50f', 'shift_post7f86']


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rename_checks(g):
    d = dict(g)
    ren = {'ecapa_vs_her': 'idcheck1_vs_her', 'wavlm_vs_her': 'idcheck2_vs_her', 'her_z_ecapa': 'her_z_idcheck1', 'her_z_wavlm': 'her_z_idcheck2',
           'ecapa_vs_partner': 'idcheck1_vs_partner', 'partner_z_ecapa': 'partner_z_idcheck1', 'wavlm_vs_partner': 'idcheck2_vs_partner',
           'partner_z_wavlm': 'partner_z_idcheck2', 'nearest_ecapa': 'nearest_person_idcheck1', 'nearest_wavlm': 'nearest_person_idcheck2',
           'seeds_her_z_ecapa': 'her_z_idcheck1_three_seeds'}
    out = {ren.get(k, k): v for k, v in d.items()}
    out['bounds'] = {'idcheck1': 0.512, 'idcheck2': 0.960, 'z': 3.0}
    return out


variants = {}
for v in VARS:
    d = R['variants'][v]
    g = dict(d['gates']); g['g1_distinct'] = rename_checks(g['g1_distinct'])
    variants[v] = {'eligible': d['eligible_strict'], 'eligible_if_accent_were_advisory': d['eligible_if_accent_advisory'],
                   'failed_gates': d['failed_gates'], 'gates': g, 'voice_calls': d['voice'], 'accent_calls': d['accent'],
                   'delivery_calls': d['perf'] if d['perf'].get('n') else 'not asked (budget; asked for the 3 closest variants only)',
                   'f0_median_per_line_hz': d['f0_median_per_line'], 'f0_median_of_lines_hz': d['f0_median_of_lines'],
                   'rank_keys': d['rank_keys'], 'montage': MONT[v], 'montage_sha256': sha(MONT[v]), 'line_wavs': LINES[v]}
ctl = G1['voices']
out = {
    'stage': 'voice10 JUDGE (blind)', 'written': '2026-12-08', 'audience': 'internal workflow file; the user-facing summary is JUDGE.md',
    'verdict': {
        'eligible': [], 'picks_ranked': [], 'eligible_count': 0,
        'why_none': 'no variant passes all six gates. Gate 4 (reads as a man in both halves) fails for 5 of 6; the one that passes it (blend_cbx40, 5 of 6 man) fails gate 2 (2 of 3 judges say he could be a teenager, in both halves) and gate 3 (2 of 3 hear a robotic voice, in both halves). Gate 5 (strict, real accent) fails for all 6: 0 of 3 real for every variant.',
        'eligible_if_accent_were_advisory': R['eligible_if_accent_advisory'],
        'closest_not_eligible': {
            'blend_cbx40': 'most male (5 of 6 man, 0 boy calls); ages 19-27; fails adult (teen 2 of 3 in each half) and not-processed (robotic 2 of 3 in each half); accent put-on 0 of 3 real',
            'blend_vox50f': 'passes adult, not-old and not-processed; man 2 of 3 on lines 1-5 but 1 of 3 on lines 6-10 (3 of 6 overall); one call heard 55 and raspy on lines 6-10; naturalness 5.0, best of the three asked',
            'shift_post7f86': 'passes adult, not-old and not-processed; keeps her cadence best of the man-leaning ones but heard as a woman 4 of 6 (man 1 of 3 in each half)'},
        'ranking_all_by_rank_keys_not_eligible': R['ranking_all_by_same_keys'],
        'judge_split_note': 'the gender read hinges on one judge: judge B heard a man in 10 of 12 variant halves (and called 10 of 12 robotic and gave Southern 0 to every clip); judges A and C heard a man in 3 and 2 of 12. Only blend_cbx40 got judge A to say man too.',
        'real_man_control': 'blend partner (real man, 22 by corpus metadata): man 3 of 3, heard 22, 26, 27; 1 of 3 said could be a teen; youth meter model age 22.9, no minor flag. The judges can place a real young man correctly, so the woman reads are not a judge bias against all male voices.'},
    'method': {
        'blinding': 'every clip renamed to a random code, level-matched (RMS of active frames to -23 dB), sent as 16 kHz mono with no file name; job order shuffled; all prompts gender-neutral ("one speaker"); judges told nothing about the source, the build or the intended moods; the judge script never read the unblind key',
        'judges': '3 independent calls per clip per question set, one per judge (three different audio language models via Venice, the voice7 judge set), temperature 0.3',
        'question_sets': {
            'voice': 'gender read (forced: man / woman / androgynous leaning male / androgynous leaning female / boy under 18 / girl under 18), heard age (bracket + years), could be a teenager or minor, sounds old, narrator, heavy rasp, robotic, processed or pitch-shifted, famous person. Asked separately on lines 1-5 and lines 6-10 of every variant (6 calls per variant). Words not given.',
            'accent': 'Southern US strength 0-10, real vs put-on (forced), rural East Texas believability 0-10, consistency 0-10, famous person. Full 10-line montage (3 calls per variant), not per half: budget.',
            'delivery': 'per-line emotion (12 labels; words given, intended mood never given), per-line Southern 0-10, naturalness, liveliness, real person 0-10, one voice, famous person. Full 10-line montage, asked only for the 3 variants with the most man votes after the voice set (blend_cbx40, blend_vox50f, shift_p8f83): budget.'},
        'gate_rules': R['gate_rules'].replace('ECAPA', 'voice-ID check 1').replace('WavLM', 'voice-ID check 2'),
        'gate1': {'method': 'judge re-run on the pod with fresh embeddings for every clip (no builder cache), 10-clip centroid of the 10 picked lines vs a random 10-clip centroid of each person, 200 draws, seeds 1010 (main), 1011 and 1012 (stability); z over the 57 strangers only (her and the partner never in the mean or sd)',
                  'stranger_set': {'n': 57, 'men_by_voice': 30, 'women_by_voice': 27, 'labelled_adult_men_added_round10': 19, 'note': '11 more of the round-9 strangers are labelled women but sound male'},
                  'files_checked': 'all 60 judged line files hashed locally and on the pod: 60 of 60 identical',
                  'control_plain_clone_of_her': {'idcheck1': ctl['ctl_plain_clone_of_her']['ecapa']['her'], 'her_z': ctl['ctl_plain_clone_of_her']['ecapa']['her_z'], 'idcheck2': ctl['ctl_plain_clone_of_her']['wavlm']['her'], 'pass': ctl['ctl_plain_clone_of_her']['gate1_pass'], 'note': 'a plain copy of her voice fails, so the check catches a copy'},
                  'control_partner_own_sentences': {'nearest_stranger_idcheck1': ctl['ctl_partner_own_sentences']['ecapa']['nearest_person'], 'nearest_z': ctl['ctl_partner_own_sentences']['ecapa']['nearest_z'], 'note': 'a real man also has a nearest stranger near z 2.6, for scale'}},
        'meter': 'youth meter run locally on the judged clips (full montage and each half); it is calibrated on women, so for a male voice only its minor flag and model age >= 20 are used as a gate; its young/old verdict is reported, not gated',
        'words': 'speech recogniser re-run on the pod on the 60 judged files; dialect normaliser as round 9 (gonna = going to, welp = well, laughs ignored)'},
    'variants': variants,
    'anchors': {a: {'what': d['what'], 'voice_calls': d['voice'], 'accent_calls': d['accent'], 'meter': d['meter']} for a, d in R['anchors'].items()},
    'blind_key': f'{J}/unblind.json',
    'venice': {'usd_this_stage_token_priced': SPEND_TOKENS, 'usd_this_stage_balance_measured': SPEND_BAL, 'calls_billed': R['venice']['calls_billed'],
               'by_judge_usd': {JUDGE_LABEL[m]: u for m, u in R['venice']['by_model'].items()},
               'usd_workflow_so_far': round(BUILDERS + SPEND_BAL, 4), 'workflow_cap_usd': 3.0, 'stage_cap_usd': 2.0,
               'balance_after_usd': round(BAL_AFTER, 2), 'balance_floor_usd': 5.0},
    'pod': {'id': 'mcqzj38h4ilxc9', 'name': 'taylor-voice-3', 'left': 'RUNNING (not stopped, as instructed for this stage); no judge job left running on it', 'pod_dir': '/workspace/taylor/voice10/judge'},
    'raw_files': {'gate1': f'{J}/res/g1.json', 'words': f'{J}/res/wer.json', 'f0': f'{J}/res/f0.json', 'meter': f'{J}/meter/meter.jsonl',
                  'judge_replies': f'{J}/venice_out.json', 'spend_log': f'{J}/venice_out.json.spend.log', 'summary': f'{J}/summary_raw.json',
                  'clips': f'{J}/clips', 'tools': f'{J}/tools', 'pod_script': f'{J}/pod/judge_g1.py'},
}
json.dump(out, open(f'{J}/JUDGE.json', 'w'), indent=1)

# ---------------------------------------------------------------- JUDGE.md
V = R['variants']
def gv(v, g): return V[v]['gates'][g]
def P(b): return 'pass' if b else '**FAIL**'
def split(lst):
    c = {}
    for x in lst:
        x = {'androgynous, leaning male': 'andro-male', 'androgynous, leaning female': 'andro-female', 'boy (under 18)': 'boy', 'girl (under 18)': 'girl'}.get(x, x)
        c[x] = c.get(x, 0) + 1
    return ', '.join(f'{k} {n}' for k, n in sorted(c.items(), key=lambda kv: -kv[1]))
def ages(v): return ', '.join(str(int(a)) for a in V[v]['voice']['lines_1_5']['age_years']) + ' / ' + ', '.join(str(int(a)) for a in V[v]['voice']['lines_6_10']['age_years'])
def bad3(v):
    y = gv(v, 'g3_not_old_not_processed')['yes_counts_lines_1_5_and_6_10']
    nm = {'sounds_old': 'old', 'narrator_like': 'narrator', 'heavy_rasp': 'rasp', 'robotic': 'robotic', 'processed_or_pitch_shifted': 'processed'}
    s = [f"{nm[k]} {a}/{b}" for k, (a, b) in y.items() if a or b]
    return '; '.join(s) if s else 'none'

hdr = '| Check | ' + ' | '.join(VARS) + ' |\n|---|' + '---|' * len(VARS) + '\n'
rows = []
rows.append('| 1. Voice-ID check 1 vs her (under 0.512) | ' + ' | '.join(f"{gv(v,'g1_distinct')['ecapa_vs_her']:.3f}" for v in VARS) + ' |')
rows.append('| 1. Voice-ID check 2 vs her (under 0.960) | ' + ' | '.join(f"{gv(v,'g1_distinct')['wavlm_vs_her']:.3f}" for v in VARS) + ' |')
rows.append('| 1. Her outlier score, check 1 (3 or less) | ' + ' | '.join(f"{gv(v,'g1_distinct')['her_z_ecapa']:.2f}" for v in VARS) + ' |')
rows.append('| 1. Partner, check 1 / outlier (blends only) | ' + ' | '.join((f"{gv(v,'g1_distinct')['ecapa_vs_partner']:.3f} / {gv(v,'g1_distinct')['partner_z_ecapa']:.2f}" if v.startswith('blend') else 'not blended') for v in VARS) + ' |')
rows.append('| **1. Distinct** | ' + ' | '.join(P(gv(v, 'g1_distinct')['pass']) for v in VARS) + ' |')
rows.append('| 2. Meter: model age, minor flag (full / 1-5 / 6-10) | ' + ' | '.join(
    f"{gv(v,'g2_adult')['meter_montage']['model_age']:.0f} / {gv(v,'g2_adult')['meter_lines_1_5']['model_age']:.0f} / {gv(v,'g2_adult')['meter_lines_6_10']['model_age']:.0f}, no flag" for v in VARS) + ' |')
rows.append('| 2. Judges: "could be a teenager" (1-5 / 6-10) | ' + ' | '.join(f"{gv(v,'g2_adult')['judge_minor_calls']['lines_1_5'].split()[0]} / {gv(v,'g2_adult')['judge_minor_calls']['lines_6_10'].split()[0]} of 3" for v in VARS) + ' |')
rows.append('| **2. Adult** | ' + ' | '.join(P(gv(v, 'g2_adult')['pass']) for v in VARS) + ' |')
rows.append('| 3. Yes answers (1-5 / 6-10, of 3) | ' + ' | '.join(bad3(v) for v in VARS) + ' |')
rows.append('| **3. Not old, not processed** | ' + ' | '.join(P(gv(v, 'g3_not_old_not_processed')['pass']) for v in VARS) + ' |')
rows.append('| 4. Gender read, lines 1-5 | ' + ' | '.join(split(gv(v, 'g4_reads_as_man')['split_lines_1_5']) for v in VARS) + ' |')
rows.append('| 4. Gender read, lines 6-10 | ' + ' | '.join(split(gv(v, 'g4_reads_as_man')['split_lines_6_10']) for v in VARS) + ' |')
rows.append('| **4. Reads as a man** | ' + ' | '.join(P(gv(v, 'g4_reads_as_man')['pass']) for v in VARS) + ' |')
rows.append('| 5. Southern 0-10 (her own clip: 1.7) | ' + ' | '.join(f"{gv(v,'g5_accent')['southern_mean']:.1f}" for v in VARS) + ' |')
rows.append('| 5. Real vs put-on (her own clip: real 3 of 3) | ' + ' | '.join(f"real {gv(v,'g5_accent')['real_votes']}" for v in VARS) + ' |')
rows.append('| **5. Accent real** | ' + ' | '.join(P(gv(v, 'g5_accent')['pass']) for v in VARS) + ' |')
rows.append('| 6. Worst line word error (0.15 or less) | ' + ' | '.join(f"{gv(v,'g6_words')['wer_max']:.3f}" for v in VARS) + ' |')
rows.append('| **6. Words right** | ' + ' | '.join(P(gv(v, 'g6_words')['pass']) for v in VARS) + ' |')
rows.append('| Heard ages (1-5 / 6-10) | ' + ' | '.join(ages(v) for v in VARS) + ' |')
rows.append('| Speaking pitch, median of lines (Hz) | ' + ' | '.join(f"{V[v]['f0_median_of_lines']:.0f}" for v in VARS) + ' |')
rows.append('| **All six** | ' + ' | '.join('no' for v in VARS) + ' |')
table = hdr + '\n'.join(rows) + '\n'

pf = {v: V[v]['perf'] for v in ('blend_cbx40', 'blend_vox50f', 'shift_p8f83')}
def nums(xs): return ', '.join(str(int(x)) for x in xs)
deliv = '| Variant | Naturalness 0-10 (3 judges) | Liveliness 0-10 | Mood right | Southern per line |\n|---|---|---|---|---|\n' + '\n'.join(
    f"| {v} | {p['naturalness_mean']} ({nums(p['naturalness'])}) | {p['liveliness_mean']} ({nums(p['liveliness'])}) | {round(100 * p['emotion_correct_rate'])} % ({p['lines_most_judges_right']} of 10 lines by most judges) | {p['per_line_southern_mean']} |"
    for v, p in pf.items()) + '\n'

A = R['anchors']
her, ta, pa = A['anchor_her'], A['anchor_taylorA_r9'], A['anchor_partner']
md = f"""# Voice round 10: blind judging result

## Bottom line
- **No voice passes every check this round.** I am not recommending any of the six as Taylor yet.
- **The main problem is still "does he sound like a man".** Five of the six were heard as a woman by most judges in at least one half of his lines.
- **blend_cbx40 is the only one most judges heard as a man, in both halves.** That held for 5 of 6 answers, and no judge called him a boy. But 2 of 3 judges said he could pass for a teenager, in both halves (heard ages 19-27). And 2 of 3 heard a robotic, synthetic voice. So he fails the adult check and the not-processed check.
- **blend_vox50f and shift_post7f86 sound adult and natural enough.** Neither was heard as robotic or a minor by most judges. But they split between man and woman: 3 of 6 and 2 of 6 answers said man.
- **shift_p7f86 keeps most of her cadence. It was heard as a woman 6 of 6.**
- **The accent fails for every voice.** All six were called put-on by 3 of 3 judges. That includes round 9's Taylor A, re-judged here. Her own clip was called real 3 of 3, but mostly General American (Southern 1.7 of 10).
- **Check on the judges:** the real 22-year-old man in the blend was heard as a man 3 of 3, aged 22-27. So the judges can recognise a young man. The woman answers are not a bias against male voices.
- **Why the answers split:** judge B heard a man in 10 of 12 halves, but called 10 of 12 robotic. Judges A and C heard a woman in most of them. To pass, a voice needs judge A or C to say man in both halves. Only blend_cbx40 got that.

**Closest misses. None passes, so these are for your ear only, if you want to hear them:**
- `{MONT['blend_cbx40']}`: most male, but heard as young and synthetic.
- `{MONT['blend_vox50f']}`: adult; man on lines 1-5, more woman on lines 6-10.
- `{MONT['shift_post7f86']}`: adult; a shift voice, so it keeps her cadence; mostly heard as a woman.

## The checks, side by side

{table}
Notes on the table:
- Voice-ID numbers are from my own fresh re-run. They match the builders' to within 0.002 on every voice.
- blend_vox50f's closest person on check 1 is one anonymous stranger, at outlier score 3.7. That is neither her nor the partner, so it does not fail check 1. A real man's own clips also have a nearest stranger near 2.6.
- The youth meter found no minor flag and heard every voice as 27-36. It was built on women, so its young/old verdict is reported but not used as a pass/fail.
- "could be a teenager" counts a yes, a "boy" answer or an under-18 age bracket.

## Delivery (asked for the three with the most "man" answers)

{deliv}
- The judges disagree widely here. One judge gives 7-8 to every voice, and one gives 1-3.
- The moods came through on blend_cbx40 and blend_vox50f: most judges got 9 of 10 lines right. On shift_p8f83, two judges heard a flat reading on every line.

## Anchors (judged blind with the rest)

| Anchor | Heard as | Ages | Southern 0-10 | Real or put-on |
|---|---|---|---|---|
| Her own speech (lineup clip) | {split(her['voice']['gender_read'])} | {nums(her['voice']['age_years'])} | {her['accent']['southern_mean']} | real {her['accent']['real_votes']} of 3 |
| Round 9 Taylor A | {split(ta['voice']['gender_read'])} | {nums(ta['voice']['age_years'])} (2 of 3 said "older") | {ta['accent']['southern_mean']} | real {ta['accent']['real_votes']} of 3 |
| Blend partner (real man, 22) | {split(pa['voice']['gender_read'])} | {nums(pa['voice']['age_years'])} | not asked | not asked |

- Round 9 Taylor A was heard as about 27 in round 9. This time two judges put it in the 50s. The judges are noisy on age, which is one reason every number above has its three answers shown.

## What the judges said (short)
- On blend_cbx40: "a youthful and casual male voice that sounds around 19 years old and could easily pass for a teenager"; "a young adult man in his mid-20s ... overly even cadence ... noticeably synthetic".
- On shift_p7f86: "a warm, expressive female voice with a natural southern drawl".
- On the accent, every built voice: Southern words on top of General American vowels, delivered like a performance.
- Famous-person check: 1 of the 78 answers named a well-known voice actress, for shift_p7f86. No other answer named anyone.

## What this suggests for the next build (judge's view, not a decision)
- The strongest man read came from the blend path (blend_cbx40), where the partner's voice changes the timbre. The shift path keeps her cadence, and these judges mostly hear a woman even at about 127-134 Hz. That matches what the shift builder found.
- On the blend path, the remaining problems are a young, teenage edge and a synthetic sound. They are not about gender. A slightly older-sounding partner, or calmer delivery settings, may move blend_cbx40 past the teen and robotic checks.
- The accent will not pass "real" with these lines and this source. Her own speech is heard as General American. The Southern words in his lines make the judges call it put-on. You said you can adjust it either way, so this needs your ear more than theirs.

## How this was judged
- I re-ran the distinctness check on the pod, on the exact files you would hear. All 60 line files were byte-identical on the pod and here. I used fresh voice measurements and three new random seeds.
- The comparison set has 57 anonymous strangers, 30 of whom sound male. Her and the partner's outlier scores were computed against the strangers only. A plain copy of her voice fails clearly (0.899, outlier 9.0), so the check catches a copy.
- The word check was re-run on the pod. Every line of every voice is at 0.12 or less.
- Each clip got a random name. Clips were level-matched and sent in shuffled order. Every question called the speaker "one speaker", never "he" or "she". The judges were told nothing about how the voices were made, or the moods intended.
- Each question was asked 3 times, once to each of three different AI listening models. The gender and age questions were asked separately on lines 1-5 and lines 6-10.
- **Budget limits.** I asked the accent questions once per voice, on all 10 lines, not per half. The delivery questions went only to the three most male-sounding voices, to stay under the 2 USD cap.
- **Judging cost:** {SPEND_BAL:.2f} USD this stage, measured from the account balance. The token-priced figure is {SPEND_TOKENS:.2f} USD. The voice round has now used about {BUILDERS + SPEND_BAL:.2f} USD of its 3 USD cap. Your Venice balance is {BAL_AFTER:.2f} USD.
- The GPU server was left running, as this stage was told to. It needs to be stopped at the end of the round.
"""
open(f'{J}/JUDGE.md', 'w').write(md)
print('written', len(md), 'chars')
