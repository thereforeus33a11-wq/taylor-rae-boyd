"""Cut all final clips, write transcripts and per-source manifests. python -I finalize.py"""
import json, os, subprocess, hashlib, shutil, re
S7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7'
SL = S7 + '/shortlist'; W = SL + '/work'; REFS = SL + '/refs'; PY = S7 + '/find_globe/venv/bin/python'
env = dict(os.environ, REFS=REFS)
if os.path.isdir(REFS): shutil.rmtree(REFS)
subprocess.run([PY, '-I', SL + '/tools/build_specs.py', W + '/picks_final.json', W + '/spec_final.json', W + '/man_final.json'], check=True, env=env)
cut = subprocess.run([PY, '-I', SL + '/tools/cut.py', W + '/spec_final.json'], check=True, capture_output=True, text=True).stdout
cuts = {json.loads(l)['out']: json.loads(l) for l in cut.splitlines() if l.strip()}
man = json.load(open(W + '/man_final.json'))
second = {os.path.basename(os.path.dirname(k)) + '/' + os.path.basename(k): v for k, v in json.load(open(W + '/asr/clips_small.json')).items()}
ren = {'lv_hester/ref_alt_southern.wav': 'lv_hester/ref.wav', 'lv_hester/ref.wav': 'lv_hester/ref_alt.wav'}  # second pass ran before the rename
second = {k2: second[k1] for k1, k2 in [(k, ren.get(k, k)) for k in second]} | {}
second2 = {}
for k, v in json.load(open(W + '/asr/clips_small.json')).items():
    kk = os.path.basename(os.path.dirname(k)) + '/' + os.path.basename(k)
    kk = {'lv_hester/ref.wav': 'lv_hester/ref_alt_southern.wav', 'lv_hester/ref_alt.wav': 'lv_hester/ref.wav'}.get(kk, kk)
    second2[kk] = v
override = {
 'lv_castille/ref_alt_accent.wav': 'He was neither wrathful, cruel, nor tyrannical, but just and gentle as a king could be. During his reign he made a royal proclamation for a general assembly of all the birds and beasts.',
 'lv_castille/emo_2_eager.wav': '"Oh, do just keep a nice hot cup of tea for me," she called out. "I am starving."',
 'lv_hester/emo_3_exasperated.wav': '"But it is preposterous! Impossible!" she protested. "Why me?"',
}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def dur(p): return round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout), 2)
LV = {
 'comichistoryofus_01_nye.mp3': ('https://archive.org/download/comic_history_us_0807_librivox/comichistoryofus_01_nye.mp3', 'http://creativecommons.org/licenses/publicdomain/', 'A Comic History of the United States (Bill Nye, d. 1896), section 1 (Preface and Chapter 1)', 'https://librivox.org/comic-history-of-the-united-states-by-bill-nye/'),
 'doggieandi_01_ballantyne.mp3': ('https://archive.org/download/my_doggie_and_i_1010_librivox/doggieandi_01_ballantyne.mp3', 'http://creativecommons.org/publicdomain/mark/1.0/', 'My Doggie and I (R. M. Ballantyne, d. 1894), chapter 1', 'https://librivox.org/my-doggie-and-i-by-robert-michael-ballantyne/'),
 'angelofterror_02_wallace.mp3': ('https://archive.org/download/angel_of_terror_ah_librivox2/angelofterror_02_wallace.mp3', 'http://creativecommons.org/licenses/publicdomain/', 'The Angel of Terror (Edgar Wallace, d. 1932), section 02 = Chapter 3', 'https://librivox.org/the-angel-of-terror-by-edgar-wallace-2/'),
 'blackeyedsusan_05_phillips_128kb.mp3': ('https://archive.org/download/black_eyed_susan_2309_librivox/blackeyedsusan_05_phillips_128kb.mp3', 'none on the archive.org item; LibriVox public-domain dedication, also spoken in the recording intro', 'Black-Eyed Susan (Ethel Calvert Phillips, d. 1947), section 5', 'https://librivox.org/black-eyed-susan-by-ethel-calvert-phillips/'),
 'blackeyedsusan_06_phillips_128kb.mp3': ('https://archive.org/download/black_eyed_susan_2309_librivox/blackeyedsusan_06_phillips_128kb.mp3', 'none on the archive.org item; LibriVox public-domain dedication, also spoken in the recording intro', 'Black-Eyed Susan (Ethel Calvert Phillips, d. 1947), section 6', 'https://librivox.org/black-eyed-susan-by-ethel-calvert-phillips/'),
 'girlsofstwodes_08_meade_128kb.mp3': ('https://archive.org/download/girlsofstwodes_1311_librivox/girlsofstwodes_08_meade_128kb.mp3', 'http://creativecommons.org/publicdomain/mark/1.0/', 'The Girls of St. Wode\'s (L. T. Meade, d. 1914), section 8', 'https://librivox.org/the-girls-of-st-wodes-by-l-t-meade/'),
 'dialectaccent_vol02_psc_128kb.mp3': ('https://archive.org/download/celebration_dialects_accents_vol2_1312_librivox/dialectaccent_vol02_psc_128kb.mp3', 'http://creativecommons.org/publicdomain/mark/1.0/', 'Celebration of Dialects and Accents, Vol. 2, section 14 "South Louisiana US accent" (Aesop fable)', 'https://librivox.org/celebration-of-dialects-and-accents-vol-2-by-aesop/'),
}
g2meta = {}
for spk in ['S_002191', 'S_007685']:
    for c in json.load(open(f'{S7}/find_globe/samples/{spk}_original/meta.json'))['clips']: g2meta[c['file']] = c
srcinfo = {}
def source_record(path):
    if path in srcinfo: return srcinfo[path]
    b = os.path.basename(path)
    if b in LV:
        u, lic, title, proj = LV[b]
        r = {'kind': 'LibriVox mp3 (archive.org original file, uploader info@librivox.org)', 'url': u, 'archive_licenseurl': lic, 'title': title, 'project': proj,
             'local_file': path, 'sha256': sha(path), 'duration_s': dur(path), 'retrieved': '2026-12-05'}
    elif b in g2meta:
        c = g2meta[b]
        r = {'kind': 'GLOBE_V2 clip (speech-enhanced, 44.1 kHz)', 'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V2', 'revision': 'ff1d667d02492b92f6c019c2c35b2db04e61a077',
             'shard': c['shard'], 'row': c['row'], 'licence': 'CC0-1.0', 'local_file': path, 'sha256': sha(path), 'duration_s': dur(path), 'retrieved': '2026-12-05'}
    else:
        m = re.search(r'v3_(\d+)/trim/(?:(train-\d+-of-\d+)_)?(\d+)\.wav', path)
        spk = {'2191': 'S_002191', '7685': 'S_007685'}[m.group(1)]
        shard = 'data/' + (m.group(2) or 'train-00018-of-00181') + '.parquet'; row = int(m.group(3))
        raw = (f"{W}/v3_{m.group(1)}/audio/{(m.group(2) or 'train-00018-of-00181')}_{row:04d}.audio")
        r = {'kind': 'GLOBE_V3 clip (not enhanced, 24 kHz; leading/trailing silence trimmed here)', 'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V3',
             'revision': '0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72', 'shard': shard, 'row': row, 'licence': 'CC0-1.0', 'speaker': spk,
             'raw_flac': raw, 'raw_sha256': sha(raw), 'local_file': path, 'duration_s': dur(path), 'retrieved': '2026-12-05'}
    srcinfo[path] = r; return r
per = {}
for m in man:
    key = m['id'] + '/' + os.path.basename(m['file'])
    c = cuts[m['file']]
    if key in override: t, ts = override[key], 'second-pass ASR, corrected by hand against the first pass'
    elif key in second2 and key.startswith('lv_'): t, ts = second2[key], 'ASR (faster-whisper small, beam 5), second pass; not proof-read against the book'
    else: t, ts = m['transcript'], m['transcript_source']
    t = t.strip()
    if t.count('"') % 2 == 1: t = '"' + t
    t = t[0].upper() + t[1:]
    open(m['file'][:-4] + '.txt', 'w').write(t + '\n')
    srcs = [source_record(m['source_file'])] if 'source_file' in m else [source_record(x['source_file']) for x in m['parts']]
    e = {'file': os.path.basename(m['file']), 'label': m['label'], 'duration_s': c['dur'], 'sample_rate': c['sr'], 'channels': 1, 'format': 'WAV PCM 16-bit',
         'loudness_lufs': c['lufs'], 'true_peak_dbtp': c['tp'], 'peak_limiter_used': c['limiter'], 'sha256': c['sha256'], 'transcript': t, 'transcript_source': ts}
    if 'source_file' in m: e.update({'source_url': srcs[0]['url'], 'cut_start_s': m['start_s'], 'cut_end_s': m['end_s']})
    else: e['parts'] = [{'transcript': x['transcript'], 'source': {k: v for k, v in s.items() if k in ('url', 'revision', 'shard', 'row', 'kind')}} for x, s in zip(m['parts'], srcs)]
    per.setdefault(m['id'], {'id': m['id'], 'clips': [], 'sources': {}})
    per[m['id']]['clips'].append(e)
    for s in srcs: per[m['id']]['sources'][s['local_file']] = s
for i, d in per.items():
    d['sources'] = list(d['sources'].values())
    d['clips'].sort(key=lambda e: (not e['file'].startswith('ref'), e['file']))
    json.dump(d, open(f'{REFS}/{i}/manifest.json', 'w'), indent=1)
    print(i, [(e['file'], e['duration_s'], e['loudness_lufs']) for e in d['clips']])
