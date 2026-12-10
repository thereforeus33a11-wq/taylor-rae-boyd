"""voice12 VERIFY: assemble VERIFY.json from the work results. Usage: python -I write_verify12.py"""
import json, time

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
W = f'{S}/voice12/verify_gates/work'
split = json.load(open(f'{W}/split.json'))
f0 = json.load(open(f'{W}/f0_check.json'))
wer = json.load(open(f'{W}/wer12.json'))
pvj = json.load(open(f'{W}/prov_vs_judge.json'))
J = json.load(open(f'{S}/voice12/judge/JUDGE.json'))
ID = {'G': 'nG', 'P': 'P_flat', 'B': 'nBf', 'A': 'MX6'}


def meter(path):
    out = {}
    for l in open(path):
        r = json.loads(l)
        d = r['dnn']
        out[r['file'].split('/')[-1]] = {'model_age': d['dnn_age_years'], 'p_child_max': d['dnn_p_child_max'],
                                          'youth_score': r['youth_score'], 'verdict': r['verdict'],
                                          'possible_minor_flag': r['exclude_candidate']}
    return out


m = meter(f'{W}/meter.jsonl')
mx = meter(f'{W}/meter_g_h1_xcheck.jsonl')
malt = meter(f'{W}/meter_alt_gruff.jsonl')
mlines = meter(f'{W}/meter_g_lines.jsonl')
status = json.load(open(f'{W}/pod_status_verify.json'))
res = {
    'stage': 'voice12 VERIFY (local CPU only; no pod started)',
    'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    'verdict': 'FAIL: the packed gruff MP3 (nG) trips the youth meter possible-minor flag on lines 1-5 (child reading 0.335 at 44.1 kHz, 0.330 at 24 kHz; flag above 0.30). The exact judge clip read 0.2976, so the pack chain (44.1 kHz resample, peak guard, MP3) pushed it over. Under the hard rule the gruff file must not be handed over as is. Everything else checked passes.',
    'text_fixes': ['LISTEN.md What we learned 3: "The smooth voice had the least shimmer" -> "Of the new voices, the smooth voice had the least shimmer" (round 10 C, an anchor judged this round, has less: 9.2 vs 9.9 %)'],
    'nits_not_changed': ['Taylor_v11_A_for_comparison.mp3 keeps its round-11 title tag ("most natural ..."), which round 12 no longer supports (it failed natural this round); left as is because LISTEN.md and PROVENANCE promise a byte copy of the round-11 file', 'PROVENANCE names the WORLD vocoder (a signal-processing tool, not a learned model) and soxr, as round 11 did'],
    'files_checked': 'voice12/listen/*.mp3 decoded; lines cut at the pack layout (10 judged line files + 0.6 s gaps)',
    'mp3': {k: {'decoded_s': v['decoded_s'], 'min_line_corr_with_judged_file': v['min_line_corr'],
                'line_files_are_judged_files_sha': v['all_inputs_sha_in_judge_record'],
                'build_nat_pcm_equal_to_pod_record': v['build_nat_pcm_equal_to_pod_record'],
                'corr_with_exact_judge_full_clip': v['judge_full_clip']} for k, v in split.items() if k != 'ALL_V12'},
    'all_v12': split['ALL_V12'],
    'youth_meter_packed_audio': m,
    'youth_meter_gruff_lines_1_5_crosscheck': mx,
    'youth_meter_gruff_lines_1_5_one_by_one': mlines,
    'youth_meter_gruff_alternatives_packed_equivalent': malt,
    'gruff_alternatives_note': 'packed-equivalent audio rebuilt with the pack chain (sim_pack12.py; its nG rebuild decodes sample-identical to the packed gruff MP3); alternatives in pick-rule order: nGl (rank 4), G_noflat (rank 5), G_flat (rank 7)',
    'f0': {k: {kk: v[kk] for kk in ('id', 'per_line_hz', 'median_of_line_medians', 'lines_outside_120_165', 'judge_per_line',
                                     'judge_median', 'max_abs_diff_vs_judge_hz', 'gate5_pitch_pass')} for k, v in f0.items()},
    'wer': {k: {'id': ID[k], 'per_line': [p['wer'] for p in v['per_line']], 'max': v['wer_max'], 'pass': v['pass'],
                'judge_per_line': J['voices'][ID[k]]['gates']['g7_words']['wer_per_line']} for k, v in wer.items()},
    'provenance_vs_judge': {'numbers_compared': pvj['ok'] + len(pvj['mismatches']), 'mismatches': pvj['mismatches']},
    'pod_status': status,
}
json.dump(res, open(f'{S}/voice12/verify_gates/VERIFY.json', 'w'), indent=1)
print('written')
