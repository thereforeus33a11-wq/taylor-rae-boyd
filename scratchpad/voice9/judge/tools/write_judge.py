"""Compose JUDGE.json (internal, for the pack stage) and JUDGE.md (plain English, for the user) from summary_raw.json."""
import json, hashlib
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice9/judge'; BL = f'{S}/voice9/build_light'
R = json.load(open(f'{J}/summary_raw.json'))
G1 = json.load(open(f'{J}/res/g1.json'))
key = json.load(open(f'{J}/unblind.json'))
v85, v87 = R['variants']['light_d85_U'], R['variants']['light_d87_C']
her = R['anchors']['her_combined']; h1, h2 = R['anchors']['her_original_clip'], R['anchors']['her_own_speech_excerpt_2']
old = R['anchors']['round7_voice_A_old_control']
mont = f'{BL}/light_d85_U/montage_all10.wav'
sha = hashlib.sha256(open(mont, 'rb').read()).hexdigest()


def strip(d):
    """drop per-judge model names from the per-call note lists"""
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in ('notes',)}
    if isinstance(d, list): return [strip(x) for x in d]
    return d


out = {
    'stage': 'voice9 JUDGE (blind)', 'written': '2026-12-08', 'audience': 'internal workflow file; the user-facing summary is JUDGE.md',
    'verdict': {'eligible': ['light_d85_U'], 'picks_ranked': ['light_d85_U'],
                'pick_montage': mont, 'pick_montage_sha256': sha,
                'pick_line_wavs': [f'{BL}/light_d85_U/l{i:02d}.wav' for i in range(1, 11)],
                'pod_takes': '/workspace/taylor/voice9/build_light/picked/light_d85_U (shipped picks; the local l01-l10.wav are the files judged)',
                'why_only_one': 'only one variant passed gates 1, 2, 3 and 5; light_d87_C failed gate 3 (2 of 3 judges heard it as matronly, 40 years, on lines 6-10)',
                'caveats': ['judges hear the Southern accent of every built voice as put-on (0 of 3 real), while both clips of her own speech were heard as real but mostly General American (Southern 1.83 of 10 over 6 calls)',
                            'naturalness and liveliness are modest and the three judges disagree widely (one gives 8-9, one 3-4, one 1-2 to every synthetic clip, including the round-7 control)',
                            'gate 1 outlier margin is thin: she is the nearest person on the first voice-ID check, z 2.80 (rule <= 3); the second check is far away',
                            'one of 6 age calls heard 40 and matronly on lines 6-10, one heard a slight rasp on lines 1-5, one named a famous audiobook narrator (1 of 12 calls on this voice); all minority answers',
                            'the user listens before anything is trained']},
    'method': {
        'blinding': 'every clip renamed to a random code (clip_XXXXX), level-matched, sent as 16 kHz mono audio with no file name; job order shuffled; judges told nothing about the source, the build or the intended moods; the unblind key was never read by the judge script',
        'judges': '3 independent calls per clip per question set, one per judge model (three different audio language models via Venice); temperature 0.3',
        'question_sets': {'age': 'heard age (forced bracket + years), could be taken for a minor, sounds under 20, old lady, matronly, narrator, rasp, famous person; asked separately on lines 1-5 and lines 6-10 of each variant (6 calls per variant)',
                          'accent': 'Southern US strength 0-10, real vs put-on, rural East Texas believability 0-10, accent consistency 0-10, famous person; on the full 10-line montage',
                          'perf': 'per-line emotion (12 labels, words given, mood never given) and per-line Southern 0-10, naturalness 0-10, liveliness 0-10, real person 0-10, one voice; on the full 10-line montage'},
        'anchors': {'her_original_clip': f'{S}/voice8/lineup/Voice_02.mp3 (as instructed)',
                    'her_own_speech_excerpt_2': f'{BL}/anchor/her_anchor.wav (added because the first anchor was heard as General American; same blind treatment)',
                    'old_control': f'{S}/voice7/listen/A_gmod2-mod_voxcpm2_all_moods.wav (round-7 voice A, rejected as "old lady")'},
        'gate1': 're-run independently on the pod from fresh embeddings (no builder cache), on the exact local files the user hears (uploaded, sha256 checked), voice7 method: 10-clip centroid of the voice vs random 10-clip centroid of each person, 200 draws, main seed 8128 plus 2 stability seeds; people = her 69 clean clips + the 38 voice7 strangers; FEE060 added for blends. Positive control: a plain clone of her refs fails clearly (ecapa 0.900, z 4.93; wavlm 0.992).',
        'gate2_rule': 'meter >= 6.5, no meter minor flag, meter model age >= 20 (re-run locally on the montage), AND in each half (lines 1-5, lines 6-10) fewer than 2 of 3 judges say could be under 18',
        'gate3_rule': 'meter verdict young on the montage (not old, not borderline), AND in each half fewer than 2 of 3 judges say old lady, matronly, narrator or rasp',
        'gate5': 're-run on the pod: faster ASR large model, the builders dialect normaliser, WER <= 0.15 on every line',
        'ranking_rule': 'accent distance to her own clips first (|Southern - hers|/10 + |real share - hers|), then |heard age - 21|, then naturalness + liveliness'},
    'variants': {
        'light_d85_U': strip(v85), 'light_d87_C': strip(v87),
        'light_f112_C': {'eligible': False, 'judged_blind': False, 'why': 'gate 2 fails before judging: youth meter possible-minor flag (p_child 0.93 on the montage, builder) and the builder screen heard "could be under 18" 3 of 3'},
        'post_d85p10': {'eligible': False, 'judged_blind': False, 'why': 'diagnostic only; fails gate 1 (she is the nearest person, z 3.02 > 3) and gate 3 (meter borderline 6.08, builder numbers)'},
        'blend_A30': {'eligible': False, 'judged_blind': False, 'why': 'gate 1 fails on my re-run: first voice-ID check vs the blend partner FEE060 0.604 (bound 0.512), FEE060 is the nearest person with z 3.21',
                      'gate1_rerun': strip({M: G1['voices']['blend_A30'][M] for M in ('ecapa', 'wavlm')})},
        'blend_A35g': {'eligible': False, 'judged_blind': False, 'why': 'gate 1 fails on my re-run: second voice-ID check vs her 0.980 (bound 0.960), first check 0.5095 (bound 0.512, 42 % of draws over)',
                       'gate1_rerun': strip({M: G1['voices']['blend_A35g'][M] for M in ('ecapa', 'wavlm')})},
        'ctl_plain_clone_of_her': {'control': True, 'gate1_rerun': strip({M: G1['voices']['ctl_plain_clone_of_her'][M] for M in ('ecapa', 'wavlm')})}},
    'anchors': strip(R['anchors']),
    'gate1_her_half_split_k10': G1['her_half_split_k10'],
    'blind_key': key,
    'venice_usd_this_stage': R['venice_usd_this_stage'],
    'venice_usd_workflow': {'build_light': 0.4261, 'build_blend': 0.1237, 'judge': R['venice_usd_this_stage'],
                            'total': round(0.4261 + 0.1237 + R['venice_usd_this_stage'], 4), 'cap': 3.0},
    'pod': 'mcqzj38h4ilxc9 (taylor-voice-3) left RUNNING for the pack stage, as instructed; judge files under /workspace/taylor/voice9/judge',
    'raw_files': {'judge_answers': f'{J}/venice_out.json', 'spend_log': f'{J}/venice_out.json.spend.log', 'gate1': f'{J}/res/g1.json',
                  'wer': f'{J}/res/wer.json', 'meter': f'{J}/meter/meter.jsonl', 'summary': f'{J}/summary_raw.json', 'clips': f'{J}/clips/'}}
json.dump(out, open(f'{J}/JUDGE.json', 'w'), indent=1, ensure_ascii=False)

g = v85['gates']; a = v85['age']; ac = v85['accent']; pf = v85['perf']
g7 = v87['gates']; a7 = v87['age']; ac7 = v87['accent']; pf7 = v87['perf']
md = f"""# Voice round 9: blind judging result

## Bottom line
- **One voice passes every hard check: light_d85_U.** It is the only one I recommend for your listen.
- It is heard as a grown woman of about 27 (most answers 23-27). No judge took it for a minor. It is clearly apart from the source speaker on both voice-ID checks.
- **The weak spot is the accent.** All three judges called its Southern accent put-on. They rated it {ac['southern_mean']:.1f} of 10 for Southern strength.
- Her own speech scored **{her['southern_mean_6_calls']:.1f} of 10**, and every judge called it real. On these clips, they mostly heard her as General American with a mild Southern touch.
- So the built voice sounds *more* Southern than her own clips, but less real. Your ear on this matters more than theirs.
- Naturalness and liveliness are middling: {pf['naturalness_mean']:.1f} and {pf['liveliness_mean']:.1f} of 10. Both are above the round-7 "old lady" voice ({old['perf']['naturalness_mean']:.1f} and {old['perf']['liveliness_mean']:.1f}).

**Listen to:** `{mont}` (all 10 lines, 83 s)

## The checks, side by side

| Check | light_d85_U | light_d87_C |
|---|---|---|
| 1. Distinct from her: voice-ID check 1 (must be under 0.512) | {g['g1_distinct']['ecapa_vs_her']} | {g7['g1_distinct']['ecapa_vs_her']} |
| 1. Distinct from her: voice-ID check 2 (must be under 0.960) | {g['g1_distinct']['wavlm_vs_her']} | {g7['g1_distinct']['wavlm_vs_her']} |
| 1. Her outlier score (must be 3 or less) | {g['g1_distinct']['her_z_ecapa']} | {g7['g1_distinct']['her_z_ecapa']} |
| 2. Youth meter (6.5 or more = young) | {g['g2_adult']['meter_score']}, age {g['g2_adult']['meter_model_age']}, no minor flag | {g7['g2_adult']['meter_score']}, age {g7['g2_adult']['meter_model_age']}, no minor flag |
| 2. Judges: "could be under 18" (lines 1-5 / 6-10) | {g['g2_adult']['judge_minor_yes']['lines_1_5']} / {g['g2_adult']['judge_minor_yes']['lines_6_10']} | {g7['g2_adult']['judge_minor_yes']['lines_1_5']} / {g7['g2_adult']['judge_minor_yes']['lines_6_10']} |
| 3. Judges: matronly (lines 1-5 / 6-10) | {g['g3_not_old']['judge_yes']['matronly']['lines_1_5']} / {g['g3_not_old']['judge_yes']['matronly']['lines_6_10']} of 3 | {g7['g3_not_old']['judge_yes']['matronly']['lines_1_5']} / **{g7['g3_not_old']['judge_yes']['matronly']['lines_6_10']}** of 3 |
| 3. Judges: rasp (lines 1-5 / 6-10) | {g['g3_not_old']['judge_yes']['rasp']['lines_1_5']} / {g['g3_not_old']['judge_yes']['rasp']['lines_6_10']} of 3 | {g7['g3_not_old']['judge_yes']['rasp']['lines_1_5']} / {g7['g3_not_old']['judge_yes']['rasp']['lines_6_10']} of 3 |
| Heard age (6 answers) | {', '.join(str(int(x)) for x in a['lines_1_5']['age_years'] + a['lines_6_10']['age_years'])} (mean {a['age_mean_all6']:.1f}) | {', '.join(str(int(x)) for x in a7['lines_1_5']['age_years'] + a7['lines_6_10']['age_years'])} (mean {a7['age_mean_all6']:.1f}) |
| 5. Words read right (worst line, must be 0.15 or less) | {g['g5_text']['wer_max']} | {g7['g5_text']['wer_max']} |
| **Result** | **passes** | **fails check 3** |

light_d87_C swings both ways. One judge heard a 19-year-old on lines 1-5. Two heard a matronly 40-year-old on lines 6-10. So it is out.

## Accent and delivery (blind, 3 judges each)

| Clip | Southern (0-10) | Real or put-on | Heard age |
|---|---|---|---|
| Her own speech, lineup clip | {h1['accent']['southern_mean']:.1f} | real 3 of 3 | {h1['age']['age_mean']:.1f} |
| Her own speech, second clip | {h2['accent']['southern_mean']:.1f} | real 3 of 3 | {h2['age']['age_mean']:.1f} |
| light_d85_U | {ac['southern_mean']:.1f} | put-on 3 of 3 | {a['age_mean_all6']:.1f} |
| light_d87_C | {ac7['southern_mean']:.1f} | put-on 3 of 3 | {a7['age_mean_all6']:.1f} |
| Round-7 voice A ("old lady" control) | {old['accent']['southern_mean']:.1f} | put-on 3 of 3 | {old['age']['age_mean']:.1f} |

- The judges did not agree on how Southern any built voice is. light_d85_U got 7, 5 and 0. One judge said the script is full of Southern words, but the vowels stay General American.
- The control works: all three judges heard round-7 voice A as 50 or older, and all three called it matronly.
- Mood read right, line by line: light_d85_U {int(round(pf['emotion_correct_rate'] * 100))} % of answers (most judges right on {pf['lines_most_judges_right']} of 10 lines). light_d87_C {int(round(pf7['emotion_correct_rate'] * 100))} %. Round-7 control {int(round(old['perf']['emotion_correct_rate'] * 100))} %.
- Famous-person check: one answer out of 12 said light_d85_U sounds like a known audiobook narrator. No other judge named anyone.

## The other builds
- light_f112_C: the youth meter flagged a possible minor, so it was not sent to the judges.
- post_d85p10: test build only. It was too close to her, and the meter called it borderline.
- blend_A30 and blend_A35g: both failed my re-run of the distinctness check. A30 is too close to the blend partner (0.604 against 0.512). A35g is too close to her (0.980 against 0.960).

## How this was judged
- I re-ran the distinctness check myself, on the exact files you would hear. I used fresh measurements and new random draws. The numbers matched the builders' to within 0.002.
- A plain copy of her voice fails that check clearly, so the check catches a copied voice.
- The youth meter and the word-accuracy check were also re-run.
- Each clip got a random name. Clips were level-matched and sent in shuffled order. The judges were told nothing about where the voices came from.
- Each question was asked three times, once each to three different AI listening models. Each variant's age questions were asked twice: once on lines 1-5 and once on lines 6-10.
- Judging cost: {R['venice_usd_this_stage']:.2f} USD this stage. The voice round has used {out['venice_usd_workflow']['total']:.2f} USD of its 3 USD cap.
- The voice is not trained yet. Nothing goes further until you have listened.
"""
open(f'{J}/JUDGE.md', 'w').write(md)
print(md)
