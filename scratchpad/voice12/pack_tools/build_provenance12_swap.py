"""GRUFF SWAP copy of build_provenance12.py: the packed gruff voice is now G_noflat (label gruff); the judge's first gruff pick nG
(label gruff_withheld) is listed under not_in_pack with the reason (youth meter possible-minor flag after packing, lines 1-5, 0.335).
Reads the youth-meter readings of the new packed gruff file from voice12/swap_tools/meter_swap.jsonl.

Write voice12/listen/PROVENANCE.json from the round's records (python3 -I; json/hashlib only).
Adapted from voice11/pack_tools/build_provenance.py.
User-facing: no model identifiers, no local paths, neutral labels (gruff, smooth, blend; others gruff_2 ... ; round11_A, round10_C)."""
import datetime, hashlib, json, re

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice12'
J = json.load(open(f'{V}/judge/JUDGE.json'))
PR = json.load(open(f'{V}/pack_work/pack_report.json'))
P11 = json.load(open(f'{S}/voice11/listen/PROVENANCE.json'))
L10 = json.load(open(f'{V}/lines10_him.json'))
G1 = json.load(open(f'{V}/judge/res/g1.json')) if False else None
BN = json.load(open(f'{V}/build_nat/BUILD_NAT.json'))
BG = json.load(open(f'{V}/build_gruff/RESULTS.json'))
PF = json.load(open(f'{V}/POD_FINAL.json'))

LABEL = {'G_noflat': 'gruff', 'P_flat': 'smooth', 'nBf': 'blend', 'MX6': 'round11_A', 'r10_C': 'round10_C',
         'nGl': 'gruff_2', 'nG': 'gruff_withheld', 'G_flat': 'gruff_4', 'B_flat': 'blend_2', 'nP': 'smooth_2'}
VER = json.load(open(f'{V}/verify_gates/VERIFY.json'))
MS = {}
for _l in open(f'{V}/swap_tools/meter_swap.jsonl'):
    _d = json.loads(_l)
    MS[_d['file'].rsplit('/', 1)[-1].replace('_44k.wav', '')] = {
        'model_age': _d['dnn']['dnn_age_years'], 'child_max': _d['dnn']['dnn_p_child_max'],
        'possible_minor_flag': any(f.startswith('POSSIBLE MINOR') for f in _d['flags']) or _d['exclude_candidate']}
assert len(MS) == 26 and not any(m['possible_minor_flag'] or m['child_max'] > 0.30 for m in MS.values()), 'meter flag on packed gruff audio'

GATE_NAME = {'g1_distinct': '1 distinct', 'g2_adult': '2 adult', 'g3_natural': '3 natural', 'g4_ambiguous': '4 ambiguous',
             'g5_low_gruff': '5 low (pitch)', 'g6_accent': '6 accent', 'g7_words': '7 words'}
NOTES = {'G': 'low, rough, a little hoarse, unhurried',
         'B': 'low and a little rough, smooth and deliberate delivery',
         'P': 'smooth, honeyed, deliberate, a performed Southern drawl, playful'}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def who(x):
    return {'HER': 'her (the source speaker)', 'P345': 'partner 1', 'P301': 'partner 2'}.get(x, 'a stranger')


def gates(vid):
    v = J['voices'][vid]; g = v['gates']
    a, b, c, d, e, f, w = (g[k] for k in ('g1_distinct', 'g2_adult', 'g3_natural', 'g4_ambiguous', 'g5_low_gruff',
                                          'g6_accent', 'g7_words'))
    np_ = a['idcheck1_nearest_person']; ns = a['idcheck1_nearest_stranger']
    g1 = {'pass': a['pass'],
          'voice_id_check_1_vs_her_3_seeds': a['idcheck1_her_3seeds'], 'limit_check_1': 0.512,
          'her_outlier_z_check_1_3_seeds': a['idcheck1_her_z_3seeds'], 'limit_z': 3.0,
          'voice_id_check_2_vs_her_3_seeds': a['idcheck2_her_3seeds'], 'limit_check_2': 0.96,
          'her_outlier_z_check_2_3_seeds': a['idcheck2_her_z_3seeds'],
          'nearest_person_check_1': {'who': who(np_[0]), 'score': np_[1], 'z': np_[2]},
          'nearest_stranger_check_1': {'voice_read': ns[1], 'score': ns[2], 'z': ns[3]},
          'partners_blended': ['partner 1' if p == 'p345' else 'partner 2' for p in a['partners_blended']]}
    for key, name in (('p345', 'partner_1'), ('p301', 'partner_2')):
        if key in a:
            g1[name + ('' if key in a['partners_blended'] else '_not_blended_for_reference')] = {
                'voice_id_check_1_3_seeds': a[key]['idcheck1'], 'outlier_z_check_1': a[key]['idcheck1_z'],
                'voice_id_check_2_3_seeds': a[key]['idcheck2'], 'outlier_z_check_2': a[key]['idcheck2_z']}
    g2 = {'pass': b['pass'],
          'youth_meter_model_age_all10_h1_h2': [b[m]['model_age'] for m in ('meter_full', 'meter_h1', 'meter_h2')],
          'youth_meter_child_max_all10_h1_h2': [b[m]['p_child_max'] for m in ('meter_full', 'meter_h1', 'meter_h2')],
          'youth_meter_minor_flag_judge_clips': any(b[m]['possible_minor_flag'] for m in ('meter_full', 'meter_h1', 'meter_h2')),
          'builder_meter_flag': b.get('builder_meter_flag', False),
          'could_be_teen_or_minor_calls_h1_h2': [b['minor_calls']['h1'], b['minor_calls']['h2']] if 'minor_calls' in b else None,
          'heard_ages_h1': b.get('heard_ages', {}).get('h1'), 'heard_ages_h2': b.get('heard_ages', {}).get('h2'),
          'median_heard_age': b.get('median_heard_age')}
    g3 = {'pass': c['pass'], 'yes_counts_of_3_h1_h2': c['yes_counts_h1_h2']}
    g4 = {'pass': d['pass'], 'forced_bets_man_woman': [d['bets_man'], d['bets_woman']], 'split_ok_4_2': d['subchecks']['split_ok'],
          'first_answer_counts': d['open_answers'], 'mean_sureness_0_10': d['sure_mean'], 'limit_sureness': 6.5,
          'sureness_ok': d['subchecks']['sure_ok'], 'no_majority_boy_girl_teen': d['subchecks']['no_majority_boy_girl_teen'],
          'bets_by_half_judge_1_2_3': d['bets_by_half'], 'first_answers_by_half': d['open_by_half'],
          'sureness_by_half': d['sure_by_half'], 'boy_girl_or_teen_calls_by_half': d['boy_girl_teen_by_half']}
    g5 = {'pass_pitch': e['pass'], 'speaking_pitch_hz_median_of_lines': e['f0_median_hz'], 'band_hz': [120, 165],
          'pitch_per_line_hz': e['f0_per_line'], 'lines_outside_band': e['lines_outside_120_165'],
          'low_deep_mean_0_10': e['low_deep_mean'], 'gruff_husky_mean_0_10': e['gruff_mean'],
          'gruff_target_3_5_applies': e['gruff_target_applies'], 'gruff_target_met': e['gruff_target_met'],
          'low_deep_by_half': e['low_deep_by_half'], 'gruff_by_half': e['gruff_by_half']}
    g6 = {'southern_mean_0_10': f['southern_mean'], 'southern_by_half': f['southern_by_half'], 'heard_as_real': f['real'],
          'put_on_believable': f['put_on_believable'], 'put_on_fake': f['put_on_fake'],
          'accent_heard': f['accent_heard'], 'her_own_clip': {'southern_mean': 1.67, 'heard_as_real': '3 of 3'}}
    g7 = {'pass': w['pass'], 'worst_line_word_error': w['wer_max'], 'limit': 0.15, 'word_error_per_line': w['wer_per_line']}
    dr = v['delivery_read']
    return {'eligible': v['eligible'], 'failed': [GATE_NAME[x] for x in v['failed_gates']],
            'judged_calls': v['judged_calls'], 'complete': v['complete'],
            '1_distinct': g1, '2_adult': g2, '3_natural': g3, '4_ambiguous': g4, '5_low_gruff': g5, '6_accent': g6,
            '7_words': g7,
            'delivery_read': {'claimed': {'G': 'gruff/low', 'P': 'smooth/put-on', 'B': 'blend'}.get(dr.get('claimed'), 'anchor (none claimed)'),
                              'gruff_0_10': dr['gruff_mean'], 'smooth_0_10': dr['smooth_mean'],
                              'performed_0_10': dr['performed_mean'], 'low_deep_0_10': dr['low_deep_mean'],
                              'reads_as_claimed': dr.get('reads_as_claimed'), 'by_half': dr['by_half']},
            'naturalness_mean_0_10': v.get('naturalness_mean'), 'liveliness_mean_0_10': v.get('liveliness_mean'),
            'artifact_measures_median_of_lines': {
                'melody_range_semitones_p10_p90': v['proxies_median_of_lines']['f0_range_st_p10_p90'],
                'pitch_micro_jitter_cents': v['proxies_median_of_lines']['f0_micro_jitter_cents_median'],
                'jitter_pct': v['proxies_median_of_lines']['jitter_local_pct'],
                'shimmer_pct': v['proxies_median_of_lines']['shimmer_local_pct'],
                'harmonics_to_noise_db': v['proxies_median_of_lines']['hnr_db_mean'],
                'band_4_8k_vs_0_4k_db': v['proxies_median_of_lines']['hiband_4_8k_rel_0_4k_db_voiced']},
            'famous_person_named': v.get('famous') or 'none',
            'listener_one_liners': v.get('one_lines')}


# ---------- her reference clips (same round 9 clips and the same mood map as round 11 A and B)
refclips = {c['ref_id']: c for c in P11['segments_used']['her_references_A_B']['clips']}
AB_REFS = P11['segments_used']['her_references_A_B']['by_line']
assert len(AB_REFS) == 10


def seg(ids):
    return [refclips[r] for r in sorted(set(ids))]


VC_ENGINE = {'what': 'open-weights voice-conversion engine (re-voices speech from a target speaker prompt and speaker vector)',
             'licence': 'MIT'}
TTS_ENGINE = {'what': 'open-weights speech engine with voice prompting', 'licence': 'Apache-2.0'}
VOCODER = 'WORLD signal-processing vocoder (pitch, spectral envelope, aperiodicity; no learned model), 5 ms frames, 24 kHz'


def base_steps(base):
    pitch, form, target = (4.5, 1.02, 145) if base == 'A' else (3.12, 1.00, 130)
    return [
        {'step': 1, 'what': "her 20 clean mood reference clips (round 9 data, unchanged); per line one clip chosen by mood "
                            "(the same map as round 11 A and B: her huskiest clips for the warm, blunt and late-night moods)"},
        {'step': 2, 'what': "voice conversion of her reference clips toward a three-way speaker mix (round 11's references, reused unchanged)",
         'tool': VC_ENGINE,
         'params': {'speaker_vector': 'weighted mean of three unit speaker vectors: her 0.50, partner 1 (man, 22) 0.25, partner 2 (woman, 23, North Carolina) 0.25, re-normalised',
                    'prompt': "partner 1's 12 highest-pitched read sentences joined to 10 s with a +2 semitone vocoder pitch touch",
                    'kept_from_her': 'her words, timing, melody and phrasing of the reference clips'}},
        {'step': 3, 'what': "light vocoder touch on the converted references (round 11 %s's setting)" % ('A' if base == 'A' else 'B'),
         'tool': VOCODER,
         'params': {'pitch_shift_semitones': pitch, 'toward_hz': target, 'formant_scale': form, 'aperiodicity': 'unchanged'}},
        {'step': 4, 'what': 'new this round: treble lift on the references before speech generation, against the dull 4-8 kHz band that likely read as synthetic',
         'params': {'filter': 'zero-phase high shelf +6 dB, raised-cosine transition 3 to 6 kHz'}}]


def render_step(n, delivery, takes):
    return {'step': n, 'what': 'speech generation of his 10 lines with a short delivery note (new this round)',
            'engine': dict(TTS_ENGINE, mode='controllable clone: the note is given in brackets before his line and is not spoken; '
                                             'the line\'s reference sets the voice (it does not continue her clip)',
                           params={'delivery_note': NOTES[delivery], 'guidance': 2.0, 'steps': 10, 'rendered_at_hz': 48000}),
            'takes_per_line': takes}


PICK_RULE = ('per line over its takes: word error buckets (0.05 or less first, never over 0.15) -> median pitch in 120-165 Hz -> no defects '
             '(clipping, pause over 1.2 s, edge silence, warble) -> fewest artifact flags (pitch micro-jitter over 25 cents, shimmer over 10 %, '
             '4-8 kHz band under -36 dB) -> naturalness estimate')


def nat_lines(vid):
    v = json.load(open(f'{V}/build_nat/{vid}/variant.json'))
    e = J['voices'][vid]['gates']
    out = []
    for i in range(10):
        pl = v['per_line'][f'l{i}']
        k = int(re.search(r'_t(\d)\.wav$', pl['take']).group(1))
        m = re.match(r'WORLD keep ([\d.]+) shift (-?[\d.]+) st', pl['processing'])
        proc = {'melody_keep': float(m.group(1)), 'pitch_shift_semitones': float(m.group(2))} if m else {'melody_keep': 1.0, 'pitch_shift_semitones': 0.0}
        out.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'her_ref': AB_REFS[i],
                    'take_kept': f'take {k + 1} of 3', 'after_render': proc,
                    'engine_pitch_hz_before_shift': pl['engine_f0_median_hz_before_shift'],
                    'word_error_judge_rerun': e['g7_words']['wer_per_line'][i],
                    'pitch_hz_judge_rerun': e['g5_low_gruff']['f0_per_line'][i]})
    return out


def gruff_lines(vid):
    v = BG['variants'][vid]
    e = J['voices'][vid]['gates']
    out = []
    for i in range(10):
        pl = v['lines'][str(i)]
        k = int(re.search(r'_t(\d)\.wav$', pl['take']).group(1))
        out.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'her_ref': AB_REFS[i],
                    'take_kept': f'take {k + 1} of 3' if k < 3 else f'rescue take {k - 2} of 3 (extra takes for a line whose first 3 failed a check)',
                    'after_render': {'melody_keep': 0.6, 'pitch_shift_semitones': 0.0},
                    'word_error_judge_rerun': e['g7_words']['wer_per_line'][i],
                    'pitch_hz_judge_rerun': e['g5_low_gruff']['f0_per_line'][i]})
    return out


def noflat_lines(vid):
    v = BG['variants'][vid]
    e = J['voices'][vid]['gates']
    out = []
    for i in range(10):
        pl = v['lines'][str(i)]
        k = int(re.search(r'_t(\d)\.wav$', pl['take']).group(1))
        out.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'her_ref': AB_REFS[i],
                    'take_kept': f'take {k + 1} of 3' if k < 3 else f'rescue take {k - 2} of 3 (extra takes for a line whose first 3 failed a check)',
                    'after_render': {'melody_keep': 1.0, 'pitch_shift_semitones': 0.0},
                    'word_error_judge_rerun': e['g7_words']['wer_per_line'][i],
                    'pitch_hz_judge_rerun': e['g5_low_gruff']['f0_per_line'][i]})
    return out


def pack_steps(fn):
    return PR['files'][fn]['steps']


def judged_sha(fn):
    return [l['judged_server_sha256'] for l in PR['files'][fn]['inputs_in_order']]


now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

voices = {
 'Taylor_v12_gruff_did_not_pass.mp3': {
     'label': 'gruff', 'delivery_asked': 'GRUFF/LOW: low, rough, a little hoarse, unhurried',
     'recipe': "round 11 B's references (three-way mix, raised 3.1 semitones, formants unchanged) with a treble lift; the speech engine given the gruff note; "
               'melody not flattened; no pitch step after rendering',
     'swapped_in': ('this is the second gruff file of the round. The judge\'s first gruff pick (gruff_withheld, see not_in_pack) was withheld because, '
                    'after packing, the youth meter flagged its lines 1-5 as a possible minor (child reading 0.335, limit 0.30). This voice was '
                    'swapped in as the gruff voice with the widest margin under that limit; it is also the gruffest of the gruff tries (3.0 of 10), '
                    'and ranked fourth of the eight new voices (fifth counting the two anchors)'),
     'passed_all_gates': False, 'partner_voices_blended': True,
     'processing': base_steps('B') + [render_step(5, 'G', '3 (plus 3 rescue takes on lines 5 and 8)'),
         {'step': 6, 'what': 'take choice', 'rule': PICK_RULE},
         {'step': 7, 'what': 'per-line level match by the builder (-20 LUFS, peak at most -1 dBFS, 24 kHz); these are the exact files the judges heard'}],
     'no_other_processing': 'no melody flattening, no pitch step after rendering, no EQ on the output, no denoise, no reverb, no added breath',
     'pack_steps': pack_steps('Taylor_v12_gruff_did_not_pass.mp3'),
     'judged_line_files_sha256': judged_sha('Taylor_v12_gruff_did_not_pass.mp3'),
     'packed_line_files_sha256': [l['sha256'] for l in PR['files']['Taylor_v12_gruff_did_not_pass.mp3']['inputs_in_order']],
     'judged_check': 'sha256 of the packed line files equal to the judged server files',
     'youth_meter_on_this_packed_file': {
         'what': 'the MP3 decoded at 44.1 kHz and cut at the pack layout; the same meter and settings as the verify stage; also run on the gruff part of ALL_V12.mp3',
         'rule': 'possible-minor flag (child reading above 0.30, or exclude) on the whole file, lines 1-5, lines 6-10 or any single line keeps a file out of the pack',
         'whole_file': MS['G_full'], 'lines_1_5': MS['G_h1'], 'lines_6_10': MS['G_h2'],
         'each_line': [dict(line=n, **MS['G_l%02d' % n]) for n in range(1, 11)],
         'all_v12_gruff_part': {'whole': MS['ALLG_full'], 'lines_1_5': MS['ALLG_h1'], 'lines_6_10': MS['ALLG_h2'],
                                'highest_child_reading_single_lines': max(MS['ALLG_l%02d' % n]['child_max'] for n in range(1, 11))},
         'any_flag': False},
     'gates': gates('G_noflat'), 'lines': noflat_lines('G_noflat')},
 'Taylor_v12_smooth_did_not_pass.mp3': {
     'label': 'smooth', 'delivery_asked': 'SMOOTH/PUT-ON: smooth, honeyed, deliberate, performed drawl, playful',
     'recipe': "round 11 B's references (three-way mix, raised 3.1 semitones, formants unchanged) with a treble lift; the speech engine given the smooth put-on note; "
               "melody flattened (each line keeps 60 % of its pitch swings around its own middle)",
     'passed_all_gates': False, 'partner_voices_blended': True,
     'processing': base_steps('B') + [render_step(5, 'P', '3 (plus 3 rescue takes on lines 1, 2 and 5)'),
         {'step': 6, 'what': 'take choice (made on the unflattened takes)', 'rule': PICK_RULE},
         {'step': 7, 'what': 'melody flattening (new this round)', 'tool': VOCODER,
          'rule': "every voiced frame keeps 60 % of its pitch deviation (in semitones) from the line's median pitch; median pitch, "
                  'spectral envelope and aperiodicity kept'},
         {'step': 8, 'what': 'per-line level match by the builder (-20 LUFS, peak at most -1 dBFS, 24 kHz); these are the exact files the judges heard'}],
     'no_other_processing': 'no pitch step after rendering, no EQ on the output, no denoise, no reverb, no added breath',
     'pack_steps': pack_steps('Taylor_v12_smooth_did_not_pass.mp3'),
     'judged_line_files_sha256': judged_sha('Taylor_v12_smooth_did_not_pass.mp3'),
     'judged_check': 'sha256 of the packed line files equal to the judged server files',
     'gates': gates('P_flat'), 'lines': gruff_lines('P_flat')},
 'Taylor_v12_blend_did_not_pass.mp3': {
     'label': 'blend', 'delivery_asked': 'BLEND: low and a little rough in tone, smooth and deliberate in delivery',
     'recipe': "round 11 A's references (three-way mix, raised 4.5 semitones, formants x1.02) with a treble lift; the speech engine given the blend note; "
               'lines above 160 Hz lowered toward 150 Hz (at most 3 semitones); melody flattened (keeps 60 % of its swings)',
     'passed_all_gates': False, 'partner_voices_blended': True,
     'processing': base_steps('A') + [render_step(5, 'B', 3),
         {'step': 6, 'what': 'take choice (on the unflattened takes)', 'rule': PICK_RULE},
         {'step': 7, 'what': 'melody flattening and light pitch step after rendering, per take (new this round)', 'tool': VOCODER,
          'rule': "every voiced frame keeps 60 % of its pitch deviation from the line's median pitch; a take whose median pitch is above "
                  '160 Hz is also lowered toward 150 Hz, at most 3 semitones; envelope and aperiodicity untouched; level matched'},
         {'step': 8, 'what': 'per-line level match by the builder (-20 LUFS, peak at most -1 dBFS, 24 kHz); these are the exact files the judges heard'}],
     'no_other_processing': 'no EQ on the output, no denoise, no reverb, no added breath',
     'pack_steps': pack_steps('Taylor_v12_blend_did_not_pass.mp3'),
     'judged_line_files_sha256': judged_sha('Taylor_v12_blend_did_not_pass.mp3'),
     'judged_check': 'decoded 16-bit samples of the packed line files equal the judged server files (only the WAV header differs)',
     'gates': gates('nBf'), 'lines': nat_lines('nBf')},
 'Taylor_v11_A_for_comparison.mp3': {
     'label': 'round11_A', 'delivery_asked': 'none (round 11 voice, kept as an anchor)',
     'recipe': "round 11's A, unchanged: her performance re-voiced as the three-way mix, raised 4.5 semitones, formants x1.02, "
               'speech engine in prompt continuation (no note); re-judged blind this round from the same line files',
     'passed_all_gates': False, 'partner_voices_blended': True,
     'processing': 'see round 11 PROVENANCE.json, voices_in_pack, Taylor_v11_A_did_not_pass.mp3',
     'pack_steps': ['byte copy of the round 11 pack file Taylor_v11_A_did_not_pass.mp3, new file name only (its own title tag still says round 11 A, did not pass)'],
     'sha256_round11_file': PR['files']['Taylor_v11_A_for_comparison.mp3']['sha256'],
     'judged_check': 'the 10 round 11 line files it was built from are the exact files re-judged this round (sha256)',
     'gates_this_round': gates('MX6')}}

prov = {
 'title': 'Taylor voice round 12 (gruff, smooth put-on, and a blend): listening pack provenance',
 'built_utc': now,
 'user_request': ('8 Dec: "need ya to get a androgynous voice if ya can. Or maybe like a lower gruff voice that sounds like it could be from a southern '
                  'female but ya cant tell." Asked whether that meant a gruff low tone with a smooth put-on delivery: "Lets try out both types and also '
                  'a blend of em. Want to see whats best."'),
 'verdict': 'No voice passed every gate: 0 of 8 new voices and 0 of 2 anchors. The pack holds the judge\'s pick for smooth and for blend, '
            'and for gruff the next-safest gruff voice (the judge\'s first gruff pick was withheld: after packing, the youth meter read its lines 1-5 '
            'just over the under-18 limit), each labelled did not pass, plus round 11 A for comparison, for listening only. Nothing has been trained.',
 'why_none': J['verdict'],
 'attribution': P11['attribution'][:1] + [
     'Partner voices: VCTK Corpus (CC BY 4.0), modified. Contains speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, '
     'Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, '
     'https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified. (every voice in this pack)'],
 'note_on_names': P11['note_on_names'],
 'source': P11['source'],
 'source_data_reused': "round 9 clean dataset of her speech and its 20 mood reference clips, and round 11's converted references; not re-fetched",
 'segments_used': {'her_references': {'rule': 'per line, her reference clip for the line mood (round 11 A and B map)', 'by_line': AB_REFS,
                                      'clips': seg(AB_REFS)}},
 'partners': P11['partners'],
 'test_lines': {'version': L10['version'], 'speaker': L10['speaker'], 'style_rules': L10['style_rules'], 'lines': L10['lines'],
                'moods': L10['moods']},
 'voices_in_pack': voices,
 'anchor_her_judged_blind': {
     'what': 'her own speech (lineup Voice 02), judged blind with the voices',
     'first_answer': J['anchor_her_clip']['stats']['open'], 'sureness': J['anchor_her_clip']['stats']['sure'],
     'heard_ages': J['anchor_her_clip']['stats']['age'], 'low_deep_mean': J['anchor_her_clip']['low_deep_mean'],
     'gruff_mean': J['anchor_her_clip']['gruff_mean'], 'smooth_mean': J['anchor_her_clip']['smooth_mean'],
     'performed_mean': J['anchor_her_clip']['performed_mean'], 'southern_mean': J['anchor_her_clip']['southern_mean'],
     'heard_as_real': J['anchor_her_clip']['real'], 'accent_heard': J['anchor_her_clip']['stats']['accent_heard'],
     'naturalness': J['anchor_her_clip']['naturalness_mean'],
     'youth_meter': {k: J['anchor_her_clip']['meter'][k] for k in ('model_age', 'p_female', 'possible_minor_flag')},
     'artifact_measures': J['anchor_her_clip']['proxies_median'], 'speaking_pitch_hz': 'about 200'},
 'not_in_pack': {},
 'built_not_judged': {
     'gruff_x': 'gruff, melody keep 0.6: dropped before judging, youth meter possible-minor flag on the 10-line clip (child reading 0.376); replaced by gruff_2',
     'smooth_x': 'smooth put-on, melody keep 0.6: dropped before judging, youth meter possible-minor flag (line 2 child reading 0.61) and a robotic self-screen call',
     'blend_x': 'blend, unflattened: not handed over (4-voice cap per builder); its flattened twin is the blend pick',
     'blend_y and smooth_y': 'unflattened twins of blend_2 and smooth, built on round 11 B\'s references: not handed over (4-voice cap per builder)'},
 'ranking': {'order_new_voices': [LABEL[x] for x in J['ranked_new_variants']],
             'order_with_anchors': [LABEL[x] for x in J['ranked_with_anchors']],
             'rule': J['method']['ranking_rule'],
             'picks': {'gruff': 'gruff (packed; swapped in after the judge\'s first gruff pick, gruff_withheld, was withheld after packing)',
                       'gruff_judge_first_pick': LABEL[J['picks']['G']['id']] + ' (withheld, see not_in_pack)', 'smooth': LABEL[J['picks']['P']['id']],
                       'blend': LABEL[J['picks']['B']['id']], 'overall': LABEL[J['picks']['overall']['id']]
                       if isinstance(J['picks'].get('overall'), dict) and 'id' in J['picks']['overall'] else 'smooth'}},
 'per_judge_pattern': J['per_judge_pattern'],
 'method': {
     'gate_1': J['method']['gate_1'] if 'gate_1' in J['method'] else P11['method']['gate_1'],
     'stranger_set': P11['method']['stranger_set'],
     'gate_2': P11['method']['gate_2'],
     'gate_5_and_7': P11['method']['gate_5_and_7'],
     'artifact_measures': 'per line: pitch micro-jitter (cents), jitter %, shimmer %, harmonics-to-noise, 4-8 kHz band level vs 0-4 kHz, '
                          'melody range (p10-p90 semitones); median over the 10 lines',
     'listeners': J['method']['listeners'],
     'questions': J['method']['questions'],
     'gate_rules': dict(P11['method']['gate_rules'], **{
         '5 low and gruff': 'median pitch 120-165 Hz (hard); low/deep and gruff means reported; gruff >= 3.5 is the target for the gruff and blend voices (not the smooth one)',
         '6 accent': 'Southern 0-10 and real vs put-on; a put-on accent split into believable or fake (reported, used for ranking)',
         'delivery read': 'listeners rate gruff 0-10, smooth 0-10 and performed 0-10, to see whether each voice sounds like the delivery it claims'})},
 'spend_usd': {'venice_prep': 0.0, 'venice_build_1': BN['venice_self_screen']['spend_usd'],
               'venice_build_2': BG['venice_selfscreen_usd'], 'venice_judge': J['spend']['venice_this_stage_usd'],
               'venice_pack': 0.0, 'venice_total': round(J['spend']['round12_total_usd'], 2), 'venice_cap': 3.0,
               'venice_balance_after_judge': J['spend']['balance_after_usd'],
               'gpu_hours': PF['approx_gpu_hours_round12'], 'gpu_usd_approx': PF['approx_gpu_cost_round12_usd'],
               'gpu_note': PF['cost_note']},
 'gpu': {'pods': {'taylor-voice-4': {'run_hours': PF['pods_used_this_round']['8qzmd1xtpmuebs']['run_hours'],
                                     'final_status': 'EXITED'},
                  'taylor-voice-2': {'run_hours_at_most': PF['pods_used_this_round']['30uguitjn0lb2h']['run_hours_at_most'],
                                     'final_status': 'EXITED'}},
         'note': 'GPU servers stopped (not deleted) after judging; working files stay on the network volume; no server was created this round'},
 'files': [],
 'note_on_internal_labels': ('gruff, smooth and blend are the packed voices (gruff is the swapped-in gruff voice; gruff_withheld is the judge\'s first gruff pick, '
                             'withheld after packing); round11_A is round 11\'s A and round10_C is round 10\'s C, both re-judged as anchors; '
                             'gruff_2, gruff_4 (no gruff_3: that label moved to the packed gruff voice), blend_2 and smooth_2 are the other voices judged this round. Engines: "speech engine" (open-weights, Apache-2.0), '
                             '"voice-conversion engine" (open-weights, MIT) and the WORLD vocoder; the exact builds are recorded only in the internal build files.')}

for vid in J['ranked_with_anchors']:
    if vid in ('G_noflat', 'P_flat', 'nBf', 'MX6'):
        continue
    g = gates(vid)
    v = J['voices'][vid]
    short = {'delivery_note': NOTES.get(v['delivery']) if v['delivery'] in NOTES else None,
             'failed': g['failed'], 'bets_man_woman': g['4_ambiguous']['forced_bets_man_woman'],
             'first_answers': g['4_ambiguous']['first_answer_counts'],
             'mean_sureness': g['4_ambiguous']['mean_sureness_0_10'],
             'pitch_hz': g['5_low_gruff']['speaking_pitch_hz_median_of_lines'],
             'low_deep_gruff': [g['5_low_gruff']['low_deep_mean_0_10'], g['5_low_gruff']['gruff_husky_mean_0_10']],
             'smooth_performed': [g['delivery_read']['smooth_0_10'], g['delivery_read']['performed_0_10']],
             'southern_real': [g['6_accent']['southern_mean_0_10'], g['6_accent']['heard_as_real']],
             'natural_lively': [g['naturalness_mean_0_10'], g['liveliness_mean_0_10']],
             'her_check_1_and_z': [g['1_distinct']['voice_id_check_1_vs_her_3_seeds'][0], g['1_distinct']['her_outlier_z_check_1_3_seeds'][0]],
             'minor_calls_h1_h2': g['2_adult']['could_be_teen_or_minor_calls_h1_h2'],
             'worst_word_error': g['7_words']['worst_line_word_error']}
    what = {'nGl': "gruff on round 11 A's references with a treble lift, melody keep 0.7, lines lowered toward 135 Hz",
            'nG': "gruff on round 11 A's references with a treble lift, lines above 160 Hz lowered toward 150 Hz, melody not flattened; "
                  "the judge's first gruff pick (ranked second of the new voices)",
            'G_flat': 'the same takes as gruff (the packed gruff voice), melody keep 0.6 (the clean before/after test of flattening)',
            'B_flat': "blend on round 11 B's references with a treble lift, melody keep 0.6",
            'nP': "smooth put-on on round 11 A's references (no treble lift), melody not flattened",
            'r10_C': "round 10's C, unchanged (her voice alone, lowered); anchor"}[vid]
    if vid == 'nG':
        yv = VER['youth_meter_packed_audio']
        short['withheld_reason'] = ('withheld after packing: the youth meter possible-minor flag fired on its packed lines 1-5 '
                                    '(child reading %.3f, limit 0.30; %.3f on the same audio at 24 kHz). The exact judge clip had read %.3f, just '
                                    'under the limit, so the pack chain (44.1 kHz resample, peak guard, MP3) pushed it over. Whole file %.3f, lines 6-10 %.3f, '
                                    'no flag on any of lines 1-5 alone (highest %.3f). Under the hard rule it is not in the pack.' % (
                                        yv['G_h1_44k.wav']['p_child_max'], VER['youth_meter_gruff_lines_1_5_crosscheck']['G_h1_24k.wav']['p_child_max'],
                                        VER['youth_meter_gruff_lines_1_5_crosscheck']['clip_4PUDF.wav']['p_child_max'],
                                        yv['G_full_44k.wav']['p_child_max'], yv['G_h2_44k.wav']['p_child_max'],
                                        max(x['p_child_max'] for x in VER['youth_meter_gruff_lines_1_5_one_by_one'].values())))
    if vid == 'nGl':
        ya = VER['youth_meter_gruff_alternatives_packed_equivalent']
        short['not_swapped_in'] = ('next in the judge\'s order after gruff_withheld, but its packed-equivalent audio read child %.3f (whole) and %.3f '
                                   '(lines 6-10), close to the 0.30 limit; the gruff voice with the widest margin (%.3f / %.3f / %.3f) was packed instead' % (
                                       ya['nGl_full_44k.wav']['p_child_max'], ya['nGl_h2_44k.wav']['p_child_max'],
                                       ya['G_noflat_full_44k.wav']['p_child_max'], ya['G_noflat_h1_44k.wav']['p_child_max'],
                                       ya['G_noflat_h2_44k.wav']['p_child_max']))
    if vid == 'B_flat':
        short['youth_note'] = ('not packed: one listener heard its lines 1-5 as "a pre-pubescent boy", aged 12 (1 of 3, so gate 2 still passes), '
                               'and the builder\'s own screen had also heard a teen boy (14) there')
    prov['not_in_pack'][LABEL[vid]] = dict(what=what, **short)

for c in PR['checks']:
    prov['files'].append({'file': c['file'], 'sha256': c['sha256'], 'bytes': c['bytes'], 'duration_s': c['duration_s'],
                          'lufs_i': c['measure']['lufs_i'], 'true_peak_dbtp': c['measure']['true_peak_dbtp'],
                          'format': 'mp3 %d kb/s, %s Hz, %d ch' % (round(int(c['bit_rate']) / 1000), c['sample_rate'], c['channels']),
                          'decode_ok': True, 'not_silent': c['voiced_share'] > 0.4, 'under_7_mb': c['bytes'] < 7 * 1024 * 1024,
                          'checks_ok': c['ok']})
prov['files'].append({'file': 'ALL_V12_timestamps.txt', 'sha256': sha256(f'{V}/listen/ALL_V12_timestamps.txt'),
                      'timestamps': PR['files']['ALL_V12.mp3']['timestamps']})

txt = json.dumps(prov, indent=1, ensure_ascii=False)
# judge free-text (verdict, per-judge note) names voices by internal id: relabel to the neutral labels
for k in sorted(LABEL, key=len, reverse=True):
    txt = re.sub(r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])' % re.escape(k), LABEL[k], txt)
bad = [w for w in ('/tmp/', '/workspace', 'scratchpad', 'Chatterbox', 'chatterbox', 'VoxCPM', 'voxcpm', 'Whisper', 'whisper', 'ECAPA',
                   'ecapa', 'WavLM', 'wavlm', 'pyworld', 'speechbrain', 'globe:', 'MX6', 'MX8', 'lhC', 'Fontenot', 'AshleyF', 'CAMPPlus',
                   'S3Gen', 'faster-whisper', 'large-v3', 'P_flat', 'nBf', '"nG"', 'nGl', 'B_flat', 'G_flat', 'G_noflat', 'r10_C', 'v7src',
                   'speech engine 2', 'Venice key', 'rp_key') if w in txt]
if bad:
    raise SystemExit('forbidden strings: %s' % bad)
open(f'{V}/listen/PROVENANCE.json', 'w').write(txt + '\n')
print('ok', len(txt), 'bytes;', 'not_in_pack', list(prov['not_in_pack']), 'ranking', prov['ranking']['order_with_anchors'])
