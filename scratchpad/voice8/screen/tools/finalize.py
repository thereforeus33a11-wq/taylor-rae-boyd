"""Write voice8/screen/screen.json (final) from screen_draft.json plus the hand-checked lineup choice, and copy the
lineup samples into screen/lineup/ as L01_..L10_ files for listening in order. Usage: python3 finalize.py"""
import json, shutil, hashlib, os

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/screen'
d = json.load(open(S + '/screen_draft.json'))
C = d['candidates']

LINEUP = [
    ('ami_FEE060', 'Youngest-measuring voice: meter 10 on the sample and on 5 min of her speech (model age 24); stated age 21. Spontaneous talk (natural 9/10, lively 7/10), bright and clear, least breathy of the AMI women. Canadian / General American. Limits: only 5.1 min of clean solo speech, 16 kHz headset audio.'),
    ('ia_es_ashleyf', 'The only Southern voice with a verified licence (South Louisiana; judge Southern 7-8/10). Spontaneous interview (natural 9/10). Meter 9.4 on a guest-only re-cut (median 7.8 over 5 clips), model age 24. 20 min, very clean (SNR 47 dB). Adult by evidence (mother of three); her real age is probably over 30, she just sounds young. A named private person: see the likeness note.'),
    ('ami_FEE036', 'Lower, warmer timbre (F0 165 Hz), with laughter, the liveliest of the lineup (8/10) and natural 9/10. Meter 8.15 on the sample and 9.07 on her speech (model age 22); stated age 23, USA. Limits: 5.8 min, 16 kHz.'),
    ('vctk_p329', 'Soft, breathy, the darkest top end of the lineup. Meter 10 (model age 18.5); stated age 23, American. Read news sentences, flat (lively 2/10). 26 min, studio quality.'),
    ('vctk_p341', 'Clear, fairly bright, wide pitch movement (24 semitones) in a careful reading (lively 3/10). Meter 9.78 (model age 23); stated age 26, Ohio. 27 min, studio quality.'),
    ('lv8_lipshaw', 'The liveliest reader (8/10): first-person slangy 1912 fiction, close to talking but performed (judge: Mid-Atlantic, put on). Brightest top end of the lineup. Meter 8.0 (7.0-8.6 on 4 clips, 2009-2021), model age 26. 242 min, public domain. Adult by LibriVox career (first recording 2009).'),
    ('vctk_p339', 'Light, clear, mid-high pitch (209 Hz). Meter 8.96 (model age 21); stated age 21, Pennsylvania. Read, lively 3/10. 20 min, studio quality.'),
    ('lv8_iyer', 'Highest pitch of the lineup (230 Hz), very clean, calm narration. Meter 9.65 (8.7-9.95 on 5 clips from 2014-2026), model age 25. LLM listens disagree: 25 and 26 (finder) against 35+ and matronly (this screen). The meter wins, but listen critically. Indian English accent. 61 min, public domain.'),
    ('vctk_p299', 'A low-pitched young voice for contrast (171 Hz). Meter 8.2 (model age 23); stated age 25, California. Read, lively 4/10. 23 min, studio quality.'),
    ('globe_S_009193', 'The only eligible voice the listen-proxy judge put at 18-24 (no minor flag). Meter 7.34 (model age 24.5); self-reported twenties on all 897 of her Common Voice clips. Mid pitch (190 Hz), clean but flat reading of short prompts. 30 min in GLOBE, more in Common Voice 17.'),
]
RESERVE = {
    'lv8_kristing': 'Rank 9. Lively (8/10) but British RP and a performed children\'s-fiction reading; LLM listens put her at 30, 30 and 25-34. Left out for accent, and because lv8_lipshaw already covers a lively reading.',
    'vctk_p330': 'Rank 10. Meter 9.8, but the judge heard 35+ and matronly with the darkest brightness (4/10), and the finder judge guessed 45. Not clearly young.',
    'vctk_p301': 'Rank 12. North Carolina by label, but no judge heard a Southern accent. Flat (7 semitones) with pressed phonation (H1-H2 -1.7 dB). LLM listens: 35+, 45, 55. Not clearly young.',
    'lv8_morabe': 'Rank 13. Low (161 Hz), soft and warm, British-sounding. One of her clips is borderline on the meter (6.45).',
    'globe_S_003886': 'Rank 15. Meter 6.66, just above the young cut (model age 29.6). Not clearly young.',
    'lv8_ksr': 'Rank 16. Judge heard 35+ and matronly; finder judges said 35 and 35; one borderline meter clip. British.',
    'vctk_p300': 'Rank 17. Judge heard 35+ and matronly; pressed phonation (H1-H2 -2.3 dB). Meter 7.55.',
}
HELD_NOTE = {
    'yt_CnF5sQib3MA': 'Best Texas option (Houston, says "hey y\'all"; judge 18-24, no minor flag; meter 6.8-7.8). Joins the lineup only if the YouTube page itself is shown to carry CC BY (checked from a machine that can reach youtube.com). Judge heard only a faint Southern accent (2/10).',
    'yt_s81oXqd3-d8': 'Lively and natural (8/9), meter 8.0-8.5, 33 min, but probably French/European English; licence not verified at item level.',
    'yt_fC6RR90M2OY': 'Studio-clean, says "y\'all", but one borderline meter clip (6.06) and lower pitch; licence not verified at item level.',
    'yt_E4s6jn6rMXE': 'Meter young (8.4-8.7) but noisy room (SNR 24-28 dB), real age about 30, only 7.6 min; licence not verified at item level.',
}
LIKENESS = {
    'vctk': 'pseudonymous corpus id; recorded for speech-synthesis research (VCTK was built for voice cloning)',
    'globe': 'pseudonymous Common Voice contributor; donated for speech technology',
    'ami': 'pseudonymous meeting-corpus id; recorded for research',
    'lv8': 'named LibriVox volunteer; recordings dedicated to the public domain',
    'ia': 'named private person (the archive item carries her full name); recorded for a podcast, not for speech technology',
    'yt': 'identifiable private person on her own channel',
}

lineup = []
for n, (i, why) in enumerate(LINEUP, 1):
    r = C[i]
    fam = 'lv8' if i.startswith('lv8') else i.split('_')[0]
    dst = f"{S}/lineup/L{n:02d}_{i}.wav"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(r['sample_wav'], dst)
    sha = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
    assert sha == r['sample_sha256'], i
    r['lineup_slot'] = n; r['status'] = 'lineup'; r['why'] = why; r['likeness'] = LIKENESS[fam]
    lineup.append({'slot': n, 'id': i, 'rank': r['rank'], 'listen_file': dst, 'sample_wav': r['sample_wav'], 'sha256': sha,
                   'youth_score_sample': r['meter_sample']['youth_score'], 'youth_clips_median': r['rank_inputs']['youth_clips_median'],
                   'model_age': r['meter_sample']['model_age'], 'judge_bracket': (r['listen_proxy'] or {}).get('age_bracket'),
                   'f0_median_hz': r['local']['f0_med_hz'], 'f0_range_st': r['local']['f0_range_st_p5_p95'],
                   'centroid_hz': r['local']['centroid_hz_med'], 'lively': (r['listen_proxy'] or {}).get('liveliness'),
                   'natural': (r['listen_proxy'] or {}).get('natural_talking'), 'southern': (r['listen_proxy'] or {}).get('southern_us'),
                   'minutes': r['minutes_usable'], 'sample_rate_hz': r['audio_format']['sample_rate_hz'], 'licence': r['licence'],
                   'licence_url': r['licence_url'], 'age_evidence': r['age_evidence'], 'accent': r['accent_reported'],
                   'likeness': r['likeness'], 'why': why})
for i, why in RESERVE.items():
    C[i]['status'] = 'reserve'; C[i]['why_not_lineup'] = why
for i, why in HELD_NOTE.items():
    C[i]['held_note'] = why

d['lineup'] = lineup
d['reserves'] = [{'id': i, 'rank': C[i]['rank'], 'why_not_lineup': w} for i, w in RESERVE.items()]
d['held'] = [{'id': i, 'holds': C[i]['holds'], 'note': HELD_NOTE[i]} for i in HELD_NOTE]
d['dropped'] = [{'id': i, 'reasons': C[i]['drops']} for i in C if C[i]['status'] == 'dropped']
d['rules'] = {
    'R1 licence': 'public domain, CC0 or CC BY with a quote; the licence must be on the item\'s own page (USER_VERDICTS.md). ODbL and unverified YouTube items fail.',
    'R2 possible minor': 'drop if ANY check flags a possible minor: youth meter POSSIBLE MINOR (p_child_max > 0.3 or model age < 18) on the sample or on any other clip of the speaker (finder or calibration runs), or could_be_under_18 = yes from any LLM listen (finders or this screen).',
    'R3 not young': 'drop if the youth meter says old or borderline on the sample.',
    'R4 minutes': 'drop if under 5 min of her own clean speech.',
    'R5 clip': 'drop a clip with a second voice or music, or bad audio (meter noisy flag with SNR < 25 dB). A clip with a brief second voice is re-cut when the source is on disk (Ashley).',
    'R6 duplicates': 'same person in two sources: none found (metadata; CAM++ embeddings were not discriminative enough to add anything, see SCREEN.md). GLOBE duplicate ids were already merged by the finder.',
    'ranking': 'rank_score = 0.55 youth + 0.25 lively/natural + 0.12 quality/minutes + 0.08 Southern. Youth = median meter score over all known clips, minus 1.0 if the judge heard 35+, 0.5 if matronly, 0.5 if any clip is borderline. Lively/natural = mean of judge liveliness and natural-talking (this screen and the finder screen). Quality/minutes = 0.5 judge recording quality + 0.5 min(10, minutes/3), minus 1 for 16 kHz audio.',
    'lineup choice': 'from the ranked eligible voices, all clearly young-adult (voices where every LLM listen put her at 30 or older are reserves), deliberately varied in pitch, brightness, energy and accent.',
}
os.remove(S + '/screen_draft.json')
json.dump(d, open(S + '/screen.json', 'w'), indent=1, default=str)
with open(S + '/lineup/SHA256SUMS.txt', 'w') as fh:
    for x in lineup: fh.write(f"{x['sha256']}  {os.path.basename(x['listen_file'])}\n")
print(json.dumps([{k: x[k] for k in ('slot', 'id', 'youth_score_sample', 'f0_median_hz', 'minutes')} for x in lineup]))
