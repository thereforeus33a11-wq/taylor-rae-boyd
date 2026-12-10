"""Add the shortlist decision, vet verdicts, corrections and new file provenance to SOURCES.json. python -I update_sources.py"""
import json, hashlib, subprocess, os, glob
S7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7'
SL = S7 + '/shortlist'; W = SL + '/work'
src = json.load(open(W + '/SOURCES.before_shortlist.json'))
d = {e['id']: e for e in src}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def dur(p): return round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout), 2)
h2h = json.load(open(SL + '/screen/h2h_out.json'))
def h(k):
    s = h2h[k + '|summary']; return {x: s[x] for x in ['n', 'southern_us', 'native_rural_texan', 'liveliness', 'natural_talking', 'expressiveness', 'recording_quality', 'age', 'gender', 'accent_heard', 'put_on_yes', 'girlish_yes', 'breathy_yes', 'famous']}
VET = {'lv_hendren': 'vet/lv_hendren/VET.json', 'lv_hester': 'vet/lv_hester/VET.json', 'lv_castille': 'vet/lv_castille/VET.json', 'lv_arwine': 'vet/lv_arwine/VET.json',
       'globe:S_002191': 'vet/globe_S_002191/VET.json', 'globe:S_007685': 'vet/globe_S_007685/VET.json', 'ia_es_ashleyf': 'vet/ia_es_ashleyf/vet.json',
       'ia_es_maegan': 'vet/ia_es_maegan/verdict.json', 'ia_naiomi': 'vet/ia_naiomi/vet.json', 'ia_es_denise': 'vet/ia_es_denise/verdict.json',
       'cremad_1007': 'vet/cremad_1007/VET.json', 'ltr_1901': 'vet/ltr_1901/VET.json', 'ltr_7910': 'vet/ltr_7910/VET.json'}
VERDICT = {'lv_hendren': 'doubtful', 'lv_hester': 'clean', 'lv_castille': 'clean', 'lv_arwine': 'doubtful', 'globe:S_002191': 'clean', 'globe:S_007685': 'clean',
           'ia_es_ashleyf': 'doubtful', 'ia_es_maegan': 'doubtful', 'ia_naiomi': 'doubtful', 'ia_es_denise': 'doubtful', 'cremad_1007': 'reject', 'ltr_1901': 'doubtful', 'ltr_7910': 'doubtful'}
LV_EXTRA = {
 'lv_hester': [
  ('comic_history_us_0807_librivox', W + '/dl/hester/comichistoryofus_01_nye.mp3', 'https://archive.org/download/comic_history_us_0807_librivox/comichistoryofus_01_nye.mp3', 'http://creativecommons.org/licenses/publicdomain/', 'A Comic History of the United States (Bill Nye, d. 1896), section 1; https://librivox.org/comic-history-of-the-united-states-by-bill-nye/'),
  ('my_doggie_and_i_1010_librivox', S7 + '/find_librivox/dl/hester/doggieandi_01_ballantyne.mp3', 'https://archive.org/download/my_doggie_and_i_1010_librivox/doggieandi_01_ballantyne.mp3', 'http://creativecommons.org/publicdomain/mark/1.0/', 'My Doggie and I (R. M. Ballantyne, d. 1894), chapter 1; https://librivox.org/my-doggie-and-i-by-robert-michael-ballantyne/'),
  ('good_will_to_dogs_ah_librivox', W + '/dl/hester/goodwilltodogs_1_abbott.mp3', 'https://archive.org/download/good_will_to_dogs_ah_librivox/goodwilltodogs_1_abbott.mp3', 'http://creativecommons.org/licenses/publicdomain/', 'Peace On Earth, Good-Will to Dogs (Eleanor Hallowell Abbott, d. 1958; text public domain in the USA only), chapter 1. Downloaded, not used for clips.'),
  ('rick_and_ruddy_1105_librivox', W + '/dl/hester/rickandruddy_09_garis.mp3', 'https://archive.org/download/rick_and_ruddy_1105_librivox/rickandruddy_09_garis.mp3', 'http://creativecommons.org/publicdomain/zero/1.0/', 'Rick and Ruddy (Howard R. Garis, d. 1962; text public domain in the USA only), chapter 9. Downloaded, not used for clips (mostly character voices).')],
 'lv_hendren': [
  ('black_eyed_susan_2309_librivox', S7 + '/find_librivox/dl/hendren/blackeyedsusan_06_phillips_128kb.mp3', 'https://archive.org/download/black_eyed_susan_2309_librivox/blackeyedsusan_06_phillips_128kb.mp3', 'none on the archive.org item; LibriVox public-domain dedication spoken in the intro', 'Black-Eyed Susan (Ethel Calvert Phillips, d. 1947), section 6; https://librivox.org/black-eyed-susan-by-ethel-calvert-phillips/')],
 'lv_castille': [
  ('celebration_dialects_accents_vol2_1312_librivox', W + '/dl/castille/dialectaccent_vol02_psc_128kb.mp3', 'https://archive.org/download/celebration_dialects_accents_vol2_1312_librivox/dialectaccent_vol02_psc_128kb.mp3', 'http://creativecommons.org/publicdomain/mark/1.0/', 'Celebration of Dialects and Accents, Vol. 2, section 14 "South Louisiana US accent" (Aesop); https://librivox.org/celebration-of-dialects-and-accents-vol-2-by-aesop/. 128 kbps original; the earlier local copy was the 64 kbps 22 kHz derivative.')],
}
ROLE = {
 'lv_hester': ('primary', 'Clean. Liveliest and most expressive clean voice (liveliness 5.7-7.7, expressiveness 5.0-7.0 over 4 clips), bright and clear, natural pitch centre 211 Hz with about 14 semitones of movement, close to Taylor\'s 185-210 Hz target. Huge solo catalogue (about 146 h) with emotional dialogue in her own register. Weakness: her accent is mild and judged General American on some cuts (Southern 1.2-6.3), and she reads as 30-45. Role: the lively, expressive timbre source.'),
 'globe:S_002191': ('primary', 'Clean. Most Southern clean voice: Southern 7.8 and rural East Texas 6.8 on the unenhanced V3 reference (6 answers, all female, no put-on). Warm, slightly raspy. Weakness: flat read speech and a mature, low voice (ages 34-65, F0 179 Hz). Role: the accent anchor. Use the V3 (unenhanced) copy; the enhanced V2 copy made 2 of 6 answers hear a man.'),
 'globe:S_007685': ('blend', 'Clean. Youngest-sounding clean voice (ages 28-32 in all 6 answers), warm, clear, mid pitch (192 Hz), best recording quality (8.0). Accent General American (Southern 2.3). Role: blend with S_002191 to lift its age and add clarity; blend with Hester to calm her brightness. Not an accent source. Only about 4 minutes.'),
 'lv_castille': ('blend', 'Clean. Warm, smooth, a touch of rasp; narration judged General American (Southern 1.3) and 28-45; her self-described South Louisiana accent shows only in the dialect reading (Southern 5.7 earlier). Role: low-weight blend partner for Hester (adds warmth and lowers pitch toward 185-210 Hz) and accent data for the fine-tune. Too mature to lead.'),
 'lv_hendren': ('blend_conditional', 'Doubtful (one open point: an IMDb page under her exact name, imdb.com/name/nm8568174, that nobody could read; searches found no credits). Chosen only as a conditional blend partner because her timbre is the closest to Taylor of all candidates: youthful (ages 22-35), warm, slightly raspy, medium pitch (223 Hz), and her narration is the most Southern LibriVox voice found (Southern 8.3, rural East Texas 6.7). Licence, uploader and files are confirmed. Condition: someone opens that IMDb page before any voice that contains her ships; if she is a known performer, drop her and re-run the timbre checks. Until then use her only in experiments and at most 3 % in the multi-speaker fine-tune. Never as the only timbre source.'),
 'lv_arwine': ('not_chosen', 'Doubtful. She sells voice-over work (her voice is part of her income) and her accent is General American; no accent value and higher likeness risk.'),
 'ia_es_ashleyf': ('not_chosen', 'Doubtful. Named, identifiable private guest with no documented release; the CC licence does not cover her voice rights, and Louisiana law protects a living resident\'s voice against commercial use. The episode also covers her family\'s medical story.'),
 'ia_es_maegan': ('not_chosen', 'Doubtful. Named private guest with no documented release (Louisiana voice-identity law); judges heard 2-3 voices; her child is in the episode.'),
 'ia_es_denise': ('not_chosen', 'Doubtful. Named private guest with no documented release (Louisiana voice-identity law); accent General American; a different voice at 1086-1096 s.'),
 'ia_naiomi': ('not_chosen', 'Doubtful. Music beds of unknown licence under much of the speech, sexual content, an unconfirmed co-holder company, named Louisiana resident; accent weak (Southern 3.3).'),
 'ltr_1901': ('not_chosen', 'Doubtful. Same person as lv_hester, but the LibriTTS-R audio is re-made by the Miipher neural restorer. Use the raw LibriVox files (lv_hester) instead. Its CC BY 4.0 transcripts (and MLS) may help later as text for her audio; attribution then needed.'),
 'ltr_7910': ('reserve', 'Doubtful (third-party mirror, Miipher re-synthesis, adulthood only by ear). Reserve accent-data speaker: her raw LibriVox chapters (public domain, uploaded by LibriVox) avoid the Miipher and mirror issues but need their own short vet before use. Flat reading; Southern 3.3-4.3.'),
 'cremad_1007': ('rejected', 'Reject: ODbL 1.0 / DbCL 1.0 is share-alike, which rule 1 does not allow. Also no rural East Texas accent and only 12 fixed sentences.'),
}
CORR = {
 'lv_hendren': {'licence': 'Public domain (LibriVox public-domain dedication, also spoken in the recording intro). The archive.org item black_eyed_susan_2309_librivox has NO licenseurl; the earlier note claiming creativecommons.org/licenses/publicdomain/ was wrong.'},
 'lv_castille': {'licence': 'Public domain (LibriVox public-domain dedication; archive.org licenseurl http://creativecommons.org/publicdomain/mark/1.0/ (Public Domain Mark 1.0))'},
 'lv_arwine': {'licence': 'Public domain (LibriVox public-domain dedication; archive.org licenseurl http://creativecommons.org/publicdomain/mark/1.0/ (Public Domain Mark 1.0); the reader states it in the audio)'},
 'lv_hester': {'licence': 'Public domain (LibriVox public-domain dedication; archive.org licenseurl http://creativecommons.org/licenses/publicdomain/ for angel_of_terror_ah_librivox2 and comic_history_us_0807_librivox; Public Domain Mark 1.0 for my_doggie_and_i_1010_librivox)'},
 'globe:S_007685': {'speaker_label': "S_007685 (GLOBE speaker id; GLOBE_V2 labels: United States English, female, 'twenties' (a model prediction); original Common Voice self-report on 16 GLOBE_V3 rows: thirties, female_feminine)", 'original_duration_s': 236.84},
 'globe:S_002191': {'original_duration_s': 644.08, 'minutes_available_solo': 10.73},
}
for i, e in d.items():
    if i in CORR:
        for k, v in CORR[i].items():
            if k in e and e[k] != v: e.setdefault('corrections_2026_12_05', {})[k] = {'was': e[k], 'now': v}
            e[k] = v
    if i == 'lv_hester':
        e['corrections_2026_12_05'] = e.get('corrections_2026_12_05', {}) | {'title': 'Section 02 of The Angel of Terror is Chapter 3 (section 01 holds Chapters 1 and 2), not "chapter 2".'}
        e['self_described_location'] = 'In the Comic History intro she says she reads from Georgia (her own published words in the recording). This supports a native Southern accent. No further identification attempted.'
    if i in LV_EXTRA:
        ex = []
        for ident, p, u, lic, title in LV_EXTRA[i]:
            meta = json.load(open(f'{W}/meta/{ident}.json')) if os.path.exists(f'{W}/meta/{ident}.json') else (json.load(open(f'{S7}/vet/lv_castille/ia_dialects.json')) if ident.startswith('celebration') else None)
            fm = [f for f in meta['files'] if f['name'] == os.path.basename(p)][0] if meta else {}
            ex.append({'url': u, 'archive_item': ident, 'uploader': (meta or {}).get('metadata', {}).get('uploader'), 'archive_licenseurl': lic, 'title': title,
                       'speaker_label': e['speaker_label'], 'local_file': p, 'sha256': sha(p), 'md5': md5(p), 'md5_matches_archive': fm.get('md5') == md5(p),
                       'archive_file_source': fm.get('source'), 'duration_s': dur(p), 'retrieved': '2026-12-05'})
        e['extra_files'] = ex
    if i == 'globe:S_002191':
        files = sorted(glob.glob(W + '/v3_2191/audio/*.audio'))
        e['globe_v3_copies'] = {'note': 'Same recordings, unenhanced, 24 kHz, from GLOBE_V3 (CC0-1.0). All 137 rows carry the original Common Voice labels: age thirties, gender female_feminine, accent United States English. Use these for the speaker-verification reference (truest copy of her voice).',
            'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V3', 'revision': '0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72',
            'rows': {'data/train-00006-of-00181.parquet': '109 rows, 3766-3893', 'data/train-00007-of-00181.parquet': '28 rows, 0-32'},
            'local_dir_raw': W + '/v3_2191/audio', 'local_dir_trimmed': W + '/v3_2191/trim', 'sentences': W + '/v3_2191/sentences.json', 'fetch_log_with_sha256': [W + '/v3_2191/rows6.log', W + '/v3_2191/rows7.log'],
            'n_files': len(files), 'total_duration_s': round(sum(dur(f) for f in files), 1), 'retrieved': '2026-12-05'}
    if i == 'globe:S_007685':
        files = sorted(glob.glob(W + '/v3_7685/audio/*.audio'))
        e['globe_v3_copies'] = {'note': 'Same recordings, unenhanced, 24 kHz, from GLOBE_V3 (CC0-1.0); 16 rows carry original Common Voice labels thirties / female_feminine.',
            'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V3', 'revision': '0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72', 'rows': {'data/train-00018-of-00181.parquet': '62 rows, 2133-2202'},
            'local_dir_raw': W + '/v3_7685/audio', 'local_dir_trimmed': W + '/v3_7685/trim', 'fetch_log_with_sha256': W + '/v3_7685/rows.log',
            'n_files': len(files), 'total_duration_s': round(sum(dur(f) for f in files), 1), 'retrieved': '2026-12-05'}
    sl = {'decided': '2026-12-05'}
    if i in VERDICT: sl.update({'vet_verdict': VERDICT[i], 'vet_record': S7 + '/' + VET[i]})
    if i in ROLE:
        sl['role'], sl['reason'] = ROLE[i]
    else:
        sl['role'], sl['reason'] = 'not_chosen', 'Not in this round\'s vetted candidate list, so not eligible.'
    rid = i.replace(':', '_')
    if os.path.isdir(f'{SL}/refs/{rid}'):
        sl['refs_dir'] = f'{SL}/refs/{rid}'; sl['refs_manifest'] = f'{SL}/refs/{rid}/manifest.json'
    hk = {'lv_hester': ['h_hester_doggie', 'h_hester_comic'], 'globe:S_002191': ['h_globe2191_v3', 'h_globe2191_v2'], 'globe:S_007685': ['h_globe7685_v3'], 'lv_castille': ['h_castille_narr']}.get(i)
    if hk: sl['head_to_head'] = {k: h(k) for k in hk} | {'judge_file': SL + '/screen/h2h_out.json', 'reps': 2}
    e['shortlist'] = sl
json.dump(src, open(S7 + '/SOURCES.json', 'w'), indent=1, ensure_ascii=False)
from collections import Counter
print(Counter(e['shortlist']['role'] for e in src))
