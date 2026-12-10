"""Write voice10/PREP.json: the prep stage hand-off for the builders."""
import json, sys, time
V = sys.argv[1]
her = json.load(open(f'{V}/data/her_f0.json'))
smk = {k: json.load(open(f'{V}/smoke/{k}.json')) for k in ('vox', 'cbx', 'ming', 'help')}
prov = json.load(open(f'{V}/partner/PROVENANCE.json'))
ss = json.load(open(f'{V}/strangers/STRANGERS_SUMMARY.json'))
def fs(d): return {k: d[k] for k in ('mean_hz', 'median_hz', 'p5_hz', 'p95_hz', 'range_p5_p95_st', 'p10_hz', 'p90_hz', 'range_p10_p90_st', 'sd_st', 'low_frames_frac')} | {'modal': d.get('modal')}
P = {
 'stage': 'voice10 PREP', 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
 'pod': {'id': open(f'{V}/POD.txt').read().strip(), 'name': 'taylor-voice-3', 'state_at_handoff': 'RUNNING',
         'why_this_pod': '30uguitjn0lb2h (taylor-voice-2) could not start: "not enough free GPUs on the host machine" on 8 tries, 11:37-11:46 UTC (startretry, 90 s apart); mcqzj38h4ilxc9 started on the first try at 11:46:59 UTC. No new pod was created.',
         'gpu': 'RTX PRO 6000 Blackwell Server Edition 96 GB', 'cost_per_h_usd': 2.69, 'started_utc': '2026-12-08T11:46:59Z',
         'run_wrapper': 'sh /workspace/taylor/voice10/inst/run10.sh <cbx|vox|ming|z3|help|dl> script.py [args] (cwd /workspace/taylor/voice10)',
         'reinstall_after_stop': 'sh inst/inst_base.sh, then inst_{cbx,vox,ming,z3,help,dl}.sh in parallel (each ends INSTALL-DONE; about 2-4 min, z3 longer)'},
 'installs': {'base': 'BASE-DONE', 'cbx': 'INSTALL-DONE (chatterbox-tts 0.1.7, torch 2.8.0+cu128)', 'vox': 'INSTALL-DONE (voxcpm 2.0.3)',
              'ming': 'INSTALL-DONE', 'z3': 'INSTALL-DONE (not smoke-tested; its steering sets carry an unresolved non-commercial data flag from round 7)',
              'help': 'INSTALL-DONE (faster-whisper 1.2.1 large-v3, speechbrain 1.0.3 ECAPA, WavLM-SV, praat-parselmouth 0.4.7, pyworld 0.3.5)',
              'dl': 'INSTALL-DONE (requests, pyarrow, soundfile, soxr, pyloudnorm; for downloads, run with -I)'},
 'smoke': {'reference': 'our own generated clip /workspace/taylor/voice7/smoke/ref_ours.wav (never a real person, never a built-in voice)',
           'line': smk['help']['line'], 'results': smk['help']['outputs'], 'timing': {k: smk[k] for k in ('vox', 'cbx', 'ming')},
           'note': 'cbx_vc = Chatterbox TTS output converted by ChatterboxVC into partner clip p345_c01 (F0 109 Hz, ECAPA 0.61 to the partner clip).',
           'pod_audio': '/workspace/taylor/voice10/smoke/out'},
 'dataset_check': {'pod_dir': '/workspace/taylor/voice9/data', 'wavs': 69, 'minutes': 9.42, 'sha256_mismatches': 0, 'refs': 20, 'manifest_rows': 69, 'metadata_rows': 69},
 'her_f0': {'file_pod': '/workspace/taylor/voice10/data/her_f0.json', 'file_local': f'{V}/data/her_f0.json', 'method': her['method'],
            'all_69_clips': fs(her['all_69_clips']), 'all_20_refs': fs(her['all_refs']),
            'by_mood': {m: fs(v) | {'n_refs': v['n_refs']} for m, v in her['by_mood'].items()},
            'per_ref': {k: {'mood': v['mood'], 'mean_hz': v['mean_hz'], 'median_hz': v['median_hz'], 'p5_hz': v['p5_hz'], 'p95_hz': v['p95_hz'],
                            'range_p5_p95_st': v['range_p5_p95_st'], 'modal_median_hz': (v.get('modal') or {}).get('median_hz'),
                            'modal_range_p5_p95_st': (v.get('modal') or {}).get('range_p5_p95_st'), 'low_frames_frac': v['low_frames_frac']} for k, v in her['refs'].items()},
            'note': 'About 8-10 % of her voiced frames sit below 0.6 x median (vocal fry at phrase ends, or octave-down errors); they pull p5 to about 95 Hz. The modal figures leave them out.'},
 'lines': {'local': f'{V}/lines10_him.json', 'pod': '/workspace/taylor/voice10/lines10_him.json', 'sha256': 'd6e1e05f6ba45671a2ea99e546dd4f19f4f472da639a3a64aba5cd84f31968b9'},
 'partner': {'id': 'VCTK p345 (22, M, American, Florida)', 'provenance_local': f'{V}/partner/PROVENANCE.json', 'provenance_pod': '/workspace/taylor/voice10/partner/PROVENANCE.json',
             'clips_pod': '/workspace/taylor/voice10/partner/clips/p345_c01..c10.wav (24 kHz, 8.5-11.4 s)', 'sentences_pod': '/workspace/taylor/voice10/partner/sents (397, 21.4 min)',
             'mic': 'mic2', 'f0_pooled_10_clips': prov['f0_10_clips']['pooled'], 'youth_meter': prov['youth_meter'],
             'note_for_builders': 'His speaking F0 (median 102 Hz, read speech, 7 st range) is lower than the light tenor target; take his timbre, not his pitch. Her modal median is 202 Hz: -6 st gives about 143 Hz, -7 st about 135 Hz.'},
 'strangers': {k: ss[k] for k in ('n_strangers', 'round9_set', 'added_men', 'total_by_voice', 'stranger_pairs_k10', 'notes', 'pod_files', 'licences')}
              | {'summary_local': f'{V}/strangers/STRANGERS_SUMMARY.json'},
 'venice_spend_usd': 0.0,
}
json.dump(P, open(f'{V}/PREP.json', 'w'), indent=1, ensure_ascii=False)
print('ok')
