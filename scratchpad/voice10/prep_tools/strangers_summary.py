"""Summarise the round-10 stranger set: metadata labels, voice-based sex (median F0 + age/gender model on 4-clip concatenations)."""
import json, sys
V = sys.argv[1]
st = json.load(open(f'{V}/strangers/STRANGERS.json'))
f0 = json.load(open(f'{V}/strangers/people_f0_median.json'))
gm = {}
for l in open(f'{V}/strangers/gcheck_meter.jsonl'):
    d = json.loads(l); s = d['file'].split('/')[-1][:-4].replace('globe_', 'globe:')
    gm[s] = {'p_female': round(d['dnn']['dnn_p_female'], 3), 'model_age': round(d['dnn']['dnn_age_years'], 1), 'p_child': round(d['dnn']['dnn_p_child'], 3)}
people = [s for s in f0 if s != 'HER']
added = [s for s in people if s.startswith('vctk:') or s in st['f0_median_hz']]
rows = {}
for s in people:
    lab = 'male' if s in added else 'female'
    g = gm.get(s)
    if g: voice = 'male' if g['p_female'] < 0.5 else 'female'
    else: voice = 'male' if f0[s] < 150 else 'female' if f0[s] >= 165 else 'unclear'
    rows[s] = {'set': 'added round 10' if s in added else 'round 9 / voice7 set', 'label': lab, 'f0_median_hz': f0[s],
               'gender_model': g, 'voice_reads': voice}
old = [s for s in people if s not in added]
out = {
 'n_strangers': len(people),
 'round9_set': {'n': len(old), 'labelled_women': len(old), 'voice_reads_male': sum(rows[s]['voice_reads'] == 'male' for s in old),
                'voice_reads_female': sum(rows[s]['voice_reads'] == 'female' for s in old),
                'male_sounding_ids': [s for s in old if rows[s]['voice_reads'] == 'male']},
 'added_men': {'n': len(added), 'globe': [s for s in added if s.startswith('globe:')], 'vctk': [s for s in added if s.startswith('vctk:')],
               'voice_reads_male': sum(rows[s]['voice_reads'] == 'male' for s in added),
               'dropped_while_adding': st['dropped']},
 'total_by_voice': {'male': sum(r['voice_reads'] == 'male' for r in rows.values()), 'female': sum(r['voice_reads'] == 'female' for r in rows.values()),
                    'unclear': sum(r['voice_reads'] == 'unclear' for r in rows.values())},
 'stranger_pairs_k10': st['stranger_pairs_k10'],
 'her_vs_strangers_k10': st['her_vs_strangers_k10'],
 'partner_vs_strangers_k10': st['partner'],
 'notes': [
   'Round-9 set = the voice7 38: 5 voice7 sources + 33 GLOBE ids labelled female. By voice (median F0 and an age/gender model), 11 of the 33 GLOBE ids sound male (metadata labels are wrong or the id is shared), so that set already held 11 male-sounding voices.',
   'Added: 16 GLOBE ids labelled male, US English, twenties/thirties, then 5 dropped as the same person as another added id (ECAPA centroid 0.94-0.98); kept 11. Plus 8 VCTK men aged 21-28 (mic2, sentences 025+). The partner p345 is not a stranger.',
   'Stranger-pair 10-clip centroid cosines with the men added stay under the gate bounds for men-men pairs (ECAPA p99 0.403, max 0.415; WavLM p99 0.945, max 0.955). Two round-9 GLOBE pairs already sat above the bounds (ECAPA max 0.62, WavLM max 0.974); not changed here.',
   'Use people_v10.json (pod) for the outlier z. Compute z over strangers only (HER excluded from mean and sd).'],
 'pod_files': {'people': '/workspace/taylor/voice10/strangers/people_v10.json', 'embeddings': '/workspace/taylor/voice10/strangers/emb_cache.npz (keys path|mtime, ecapa 192-d, wavlm 512-d, unit-norm; same format as round 9 sv_emb_cache.npz)',
               'report': '/workspace/taylor/voice10/strangers/STRANGERS.json', 'partner_clip_list': '/workspace/taylor/voice10/strangers/partner_people.json',
               'globe_men_audio': '/workspace/taylor/voice10/strangers/globe_men', 'vctk_audio': '/workspace/taylor/voice10/dl/vctk/wav48_silence_trimmed',
               'script': '/workspace/taylor/voice10/tools/strangers10.py'},
 'licences': {'GLOBE_V2': 'CC0-1.0 (huggingface.co/datasets/MushanW/GLOBE_V2; Common Voice derived, anonymous ids)', 'VCTK 0.92': 'CC BY 4.0 (datashare.ed.ac.uk/handle/10283/3443)',
              'voice7 LibriVox sources': 'public domain'},
 'people': rows,
}
json.dump(out, open(f'{V}/strangers/STRANGERS_SUMMARY.json', 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('n_strangers', 'round9_set', 'added_men', 'total_by_voice')}, indent=1))
