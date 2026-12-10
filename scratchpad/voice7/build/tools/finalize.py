"""Local: unpack pack.tar -> build/<variant>/<teacher>/l<i>_t<k>.wav (16 kHz mono) + full/l<i>_t<k>.wav (original rate)
+ recipe.json (sources with provenance, changes, teacher, per-take settings and seeds, screen metrics, distinctness)."""
import hashlib, json, os, subprocess, sys
V7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7'
B = f'{V7}/build'; PK = f'{B}/_pack/pack'
man = json.load(open(f'{PK}/manifest.json'))
SRC = {e['id']: e for e in json.load(open(f'{V7}/SOURCES.json'))}
REFMAN = {}
for d in ('lv_hester', 'globe_S_002191', 'globe_S_007685', 'lv_castille', 'lv_hendren'):
    REFMAN[d] = json.load(open(f'{V7}/shortlist/refs/{d}/manifest.json'))
ID2DIR = {'lv_hester': 'lv_hester', 'globe:S_002191': 'globe_S_002191', 'globe:S_007685': 'globe_S_007685', 'lv_castille': 'lv_castille', 'lv_hendren': 'lv_hendren'}
KEY2ID = {'H': 'lv_hester', 'G': 'globe:S_002191', 'Y': 'globe:S_007685', 'C': 'lv_castille', 'D': 'lv_hendren'}
TEACH = {'cbx': {'name': 'Chatterbox 0.5B', 'model': 'ResembleAI/chatterbox @5bb1f6e (chatterbox-tts 0.1.7)', 'licence': 'MIT (weights and code)',
                 'note': 'Perth inaudible watermark kept in every output'},
         'vox': {'name': 'VoxCPM2', 'model': 'openbmb/VoxCPM2 @7936080 (voxcpm 2.0.3)', 'licence': 'Apache-2.0 (weights and code)'},
         'ming': {'name': 'Ming-3.0-tts-0.5B', 'model': 'inclusionAI/Ming-3.0-tts-0.5B @ffd36ab (GitHub @c88c023)', 'licence': 'MIT (weights and code)'}}


def clip_prov(sid, clip):
    m = REFMAN[ID2DIR[sid]]
    c = next((x for x in m['clips'] if x['file'] == clip + '.wav'), None)
    if not c: return {'clip': clip}
    keep = {k: c[k] for k in ('file', 'duration_s', 'sha256', 'source_url', 'cut_start_s', 'cut_end_s', 'transcript') if k in c}
    if 'rows' in c: keep['globe_rows'] = c['rows']
    for k in c:
        if k.startswith('globe') or k in ('shard', 'parts', 'joined_from'): keep[k] = c[k]
    return keep


def source_block(sid, weight=None, role=''):
    e = SRC[sid]
    return {'id': sid, 'speaker_label_as_published': e.get('speaker_label'), 'licence': e.get('licence'),
            'licence_evidence_urls': [x.get('url') for x in e.get('licence_evidence', []) if isinstance(x, dict)],
            'vet_verdict': (e.get('shortlist') or {}).get('vet_verdict'), 'role_in_variant': role, 'weight': weight,
            'records': 'voice7/SOURCES.json (full provenance: URLs, retrieval date, sha256, durations); credits in voice7/CREDITS.md'}


summary = {}
for v, vr in man['variants'].items():
    rm = vr['ref_meta']
    srcs = {}
    for k, w in (rm.get('blend') or {}).items():
        srcs[KEY2ID[k]] = source_block(KEY2ID[k], w, 'timbre (blend weight)')
    perf = {}
    for drive, r in rm['drives'].items():
        sid, clip = r['perf']
        srcs.setdefault(sid, source_block(sid, None if rm.get('blend') else 1.0, 'timbre and performance' if not rm.get('blend') else ''))
        if 'performance' not in srcs[sid]['role_in_variant']:
            srcs[sid]['role_in_variant'] = (srcs[sid]['role_in_variant'] + '; performance clips').strip('; ')
        perf[drive] = {'performance_clip': clip_prov(sid, clip), 'performance_source': sid, 'reference_file_on_pod': f"{vr['refs_dir_on_pod']}/{r['file']}",
                       'reference_words': r['text'], 'ming_prompt_cut_s': r.get('ming_cut_s'), 'ming_prompt_words': r.get('ming_text')}
    changes = {'kind': rm.get('kind')}
    if rm.get('blend'):
        changes['blend'] = {'weights': {KEY2ID[k]: w for k, w in rm['blend'].items()}, 'method': rm.get('method'),
                            'prompt_order_dominant_last': [KEY2ID[k] for k in rm.get('prompt_order_dominant_last', [])],
                            'chatterbox_vectors': rm.get('ve_blend') if vr['chosen'].get('override_emb') else 'not overridden (timbre change applied after the blend)'}
    if rm.get('mod'): changes['timbre_change'] = rm['mod']; changes['f0_of_references_hz'] = rm.get('f0')
    if rm.get('pitch_cap'): changes['pitch_caps'] = rm['pitch_cap']
    changes['re_performance'] = 'every take is a new performance by the teacher, cloned from the changed reference; no source audio is in any take'
    for t, tr in vr['teachers'].items():
        od = f'{B}/{v}/{t}'; os.makedirs(f'{od}/full', exist_ok=True)
        takes = {}
        for name, rec in sorted(tr['takes'].items()):
            fl = f'{PK}/{v}/{t}/{name}.flac'
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', fl, '-c:a', 'pcm_s16le', f'{od}/full/{name}.wav'], check=True)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', fl, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', f'{od}/{name}.wav'], check=True)
            s = rec['settings']
            takes[name] = {'line': s['line'], 'take': s['take'], 'drive': s['drive'], 'seed': s['seed'],
                           'settings': {k: x for k, x in s.items() if k not in ('line', 'take', 'drive', 'seed', 'teacher')},
                           'screen': rec['metrics'], 'pick_score': rec['score'],
                           'sha256_full': hashlib.sha256(open(f'{od}/full/{name}.wav', 'rb').read()).hexdigest()}
        recipe = {'variant': v, 'teacher': TEACH[t], 'sources': list(srcs.values()), 'changes': changes, 'references_per_drive': perf,
                  'chosen_reference_set': vr['chosen'], 'seed_rule': 'seed = 10000 + 1000*variant_index + 300*teacher_index + 10*line + take',
                  'screen_summary': tr['screen'], 'distinctness_precheck': man['distinctness'][v].get(t), 'takes': takes,
                  'files': 'l<i>_t<k>.wav = 16 kHz mono 16-bit; full/l<i>_t<k>.wav = the take at the teacher\'s own rate (lossless)'}
        json.dump(recipe, open(f'{od}/recipe.json', 'w'), indent=1, ensure_ascii=False)
        summary[f'{v}/{t}'] = len(takes)
print(json.dumps(summary, indent=0))
