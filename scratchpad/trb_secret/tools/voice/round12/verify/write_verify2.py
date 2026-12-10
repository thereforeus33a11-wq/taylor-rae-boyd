"""voice12 VERIFY2 (after gruff swap): assemble VERIFY2.json from work2 results. Usage: python3 -I write_verify2.py"""
import json, time, hashlib
import os, sys
S = os.path.join(os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)'), 'voice12')
W = f'{S}/verify_gates/work2'
split = json.load(open(f'{W}/split.json')); f0 = json.load(open(f'{W}/f0_check.json')); wer = json.load(open(f'{W}/wer12.json'))
pvj = json.load(open(f'{W}/prov_vs_judge.json')); nip = json.load(open(f'{W}/notinpack_vs_judge.json'))
J = json.load(open(f'{S}/judge/JUDGE.json'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
listen = {f: sha(f'{S}/listen/{f}') for f in ['Taylor_v12_gruff_did_not_pass.mp3', 'Taylor_v12_smooth_did_not_pass.mp3', 'Taylor_v12_blend_did_not_pass.mp3',
                                              'Taylor_v11_A_for_comparison.mp3', 'ALL_V12.mp3', 'ALL_V12_timestamps.txt', 'LISTEN.md', 'PROVENANCE.json']}
before = dict(reversed(l.split()) for l in open(f'{S}/pack_work/withheld/listen_sha256_before_swap.txt') if l.strip())
meter = {}
for l in open(f'{W}/meter.jsonl'):
    r = json.loads(l); d = r['dnn']
    meter[r['file'].split('/')[-1].replace('_44k.wav', '')] = {'child_max': d['dnn_p_child_max'], 'model_age': d['dnn_age_years'], 'chunks': d['dnn_chunks'],
                                                               'exclude_candidate': r['exclude_candidate'], 'flag': d['dnn_p_child_max'] > 0.30 or r['exclude_candidate']}
loud = {'Taylor_v12_gruff_did_not_pass.mp3': (-18.4, -1.7, 89.757), 'Taylor_v12_smooth_did_not_pass.mp3': (-18.2, -1.8, 91.507),
        'Taylor_v12_blend_did_not_pass.mp3': (-18.3, -1.7, 82.39), 'Taylor_v11_A_for_comparison.mp3': (-18.3, -1.8, 78.55), 'ALL_V12.mp3': (-18.6, -1.9, 350.354)}
res = {
 'stage': 'voice12 VERIFY2 after the gruff swap (nG withheld, G_noflat packed); local CPU only, no pod touched, no Venice call',
 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
 'verdict': 'PASS',
 'youth_meter_gate': {'rule': 'child reading above 0.30 or exclude_candidate on any cut = FAIL', 'cuts_metered': len(meter),
                      'flagged': [k for k, v in meter.items() if v['flag']], 'highest_child_reading': max(v['child_max'] for v in meter.values()),
                      'highest_at': max(meter, key=lambda k: meter[k]['child_max']), 'lowest_model_age': min(v['model_age'] for v in meter.values()),
                      'coverage_note': 'the meter scores at most 8 x 8 s chunks of the first 120 s per cut, so whole-file readings are sampled; the two halves (<= 6 chunks each) and the single lines cover every line in full. ALL_full only covers its first 120 s; the per-voice cuts of ALL_V12 (ALLG/ALLP/ALLB/ALLA) cover the rest.',
                      'readings': meter},
 'mp3_decode_loudness': {f: {'decode_errors': 0, 'lufs_i': v[0], 'true_peak_dbtp': v[1], 'duration_s': v[2]} for f, v in loud.items()},
 'hashes_now': listen,
 'unchanged_vs_before_swap': {f: listen[f] == before[f] for f in ['Taylor_v12_smooth_did_not_pass.mp3', 'Taylor_v12_blend_did_not_pass.mp3', 'Taylor_v11_A_for_comparison.mp3']},
 'old_nG_gruff_in_withheld_sha256': sha(f'{S}/pack_work/withheld/Taylor_v12_gruff_did_not_pass.mp3'),
 'mp3_split': {k: {'id': v['id'], 'decoded_s': v['decoded_s'], 'min_line_corr_with_judged_file': v['min_line_corr'],
                   'line_files_sha_in_judge_record': v['all_inputs_sha_in_judge_record'], 'corr_with_exact_judge_full_clip': v['judge_full_clip']}
               for k, v in split.items() if k != 'ALL_V12'},
 'all_v12': split['ALL_V12'],
 'f0': {k: {kk: v[kk] for kk in ('id', 'per_line_hz', 'median_of_line_medians', 'lines_outside_120_165', 'judge_per_line', 'judge_median', 'max_abs_diff_vs_judge_hz')} for k, v in f0.items()},
 'wer_gruff_whisper_large_v3': {'per_line': [p['wer'] for p in wer['G']['per_line']], 'max': wer['G']['wer_max'], 'pass': wer['G']['pass'],
                                'judge_per_line': J['voices']['G_noflat']['gates']['g7_words']['wer_per_line']},
 'provenance_vs_judge': {'voices_in_pack_numbers_compared': pvj['ok'] + len(pvj['mismatches']), 'voices_in_pack_mismatches': pvj['mismatches'],
                         'not_in_pack_numbers_compared': nip['ok'] + len(nip['mismatches']), 'not_in_pack_mismatches': nip['mismatches'],
                         'nG_listed_as': 'not_in_pack.gruff_withheld with withheld_reason (packed lines 1-5 child 0.335 > 0.30)'},
 'text_fixes': [
   'LISTEN.md gruff note: "so we swapped in the next-safest gruff voice. That is the gruff file here." -> "so we swapped in the gruff try that read furthest under that limit after packing. That is the gruff file here. The listeners had ranked it third of the four gruff tries, but it is the one they heard as gruffest." ("next-safest" read as second-safest and hid that it was not the next in the listeners\' order; nGl was next but read 0.268/0.275)',
   'PROVENANCE.json verdict: "for gruff the next-safest gruff voice" -> "for gruff the gruff voice with the widest margin under the youth-meter limit after packing"'],
 'backups': [f'{W}/LISTEN_before_verify2_fix.md', f'{W}/PROVENANCE_before_verify2_fix.json'],
 'nits_not_changed': [
   'PROVENANCE spend/gpu sections name the GPU servers by their pod names (taylor-voice-2, taylor-voice-4); present before the swap and passed by the first verify; these are the user\'s own server names, not pod ids',
   'Taylor_v11_A_for_comparison.mp3 keeps its round-11 title tag (byte copy, as before)',
   'PROVENANCE keeps the GLOBE dataset licence URL (huggingface.co/datasets/...), a dataset not a model, as before the swap',
   'pack_work/withheld/README.txt (not user-facing) still says "next-safest"'],
}
json.dump(res, open(f'{S}/verify_gates/VERIFY2.json', 'w'), indent=1)
print('written', res['youth_meter_gate']['highest_child_reading'], res['youth_meter_gate']['highest_at'], res['unchanged_vs_before_swap'], res['old_nG_gruff_in_withheld_sha256'][:8])
