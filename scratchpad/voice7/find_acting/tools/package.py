"""Copy kept samples + originals into samples/, compute hashes/durations, write candidates.json (entries in SOURCES.json format)."""
import json, os, shutil, hashlib, subprocess, glob
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(W)
RET = '2026-12-05'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def sha1(p):
    h = hashlib.sha1(); h.update(open(p, 'rb').read()); return h.hexdigest()


def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=sample_rate,channels', '-of', 'json', p],
                       capture_output=True, text=True).stdout
    j = json.loads(r); s = j['streams'][0]
    return round(float(j['format']['duration']), 2), int(s['sample_rate']), int(s['channels'])


summ = {}
for f in sorted(glob.glob('screen/res*.json')):
    for k, v in json.load(open(f)).items():
        if k.endswith('|summary'): summ[k.split('|')[0]] = v

ES_STMT = ('Everyday Superhumans is protected under the Creative Commons Attribution 4.0 . '
           'Feel free to use our podcast as you please as long as you give us a name drop!')


def ia_ev(item, has_stmt, lic):
    ev = [{'url': f'https://archive.org/metadata/{item}', 'quote': f'"licenseurl": "{lic}"'}]
    if has_stmt:
        ev.append({'url': f'https://archive.org/details/{item}', 'quote': ES_STMT})
    return ev


def seg_list(audio, segf, skip=40):
    runs = [r[:2] for r in json.load(open(segf))['clusters']['0']['runs_ge3s'] if r[0] >= skip]
    runs = sorted(sorted(runs, key=lambda r: r[0] - r[1])[:12])
    return [[round(r[0] + 0.2, 2), round(min(r[1] - r[0] - 0.4, 14), 2)] for r in runs]


IA = {
 'ia_es_ashleyf': dict(item='AshleyFontenot', fname='Ashley Fontenot.mp3', local='dl/ia/AshleyFontenot.mp3', seg='seg/AshleyFontenot_guest.json', skip=40,
     title='Everyday Superhumans: "Ashley Fontenot" (2016-05-14)', speaker='Ashley (guest; episode titled "Ashley Fontenot")', kind='podcast_guest',
     lic='CC BY 3.0 (archive.org licenseurl); show notes say CC BY 4.0', licurl='http://creativecommons.org/licenses/by/3.0/', stmt=True,
     minutes=21.8, minutes_note='21.8 min of guest-only 3 s windows (TitaNet, host excluded); 14.2 min under a stricter filter'),
 'ia_es_maegan': dict(item='RunningforCade', fname='Meagan Richards Final Cut.mp3', local='dl/ia/RunningforCade.mp3', seg='seg/RunningforCade_guest.json', skip=40,
     title='Everyday Superhumans: "Running for Cade" (2016-03-28)', speaker='Maegan Richard (guest, as named in the show notes)', kind='podcast_guest',
     lic='CC BY 3.0 (archive.org licenseurl); show notes say CC BY 4.0', licurl='http://creativecommons.org/licenses/by/3.0/', stmt=True,
     minutes=5.35, minutes_note='5.35 min of guest-only windows'),
 'ia_es_denise': dict(item='RollinWithAlpha', fname='Alpha Final Cut.mp3', local='dl/ia/RollinWithAlpha.mp3', seg='seg/RollinWithAlpha_guest.json', skip=40,
     title='Everyday Superhumans: "Rollin With Alpha ... and the Cajun Roller Girls" (2016-03-13)', speaker='Denise (guest, roller derby player)', kind='podcast_guest',
     lic='CC BY 3.0 (archive.org licenseurl); show notes say CC BY 4.0', licurl='http://creativecommons.org/licenses/by/3.0/', stmt=True,
     minutes=9.43, minutes_note='9.43 min of guest-only windows'),
 'ia_es_caroline_joel': dict(item='112115JoelOhmerMono', fname='11-21-15 Joel Ohmer Mono.mp3', local='dl/ia/112115JoelOhmerMono.mp3', seg='seg/joel_f175.json', skip=40,
     title='Everyday Superhumans: "11 21 15 Joel Ohmer" (2015-12-20)', speaker='Caroline (co-host; the only woman in this episode)', kind='podcast_host',
     lic='CC BY 3.0 (archive.org licenseurl)', licurl='http://creativecommons.org/licenses/by/3.0/', stmt=False,
     minutes=2.69, minutes_note='2.7 min of female-pitch runs >= 4 s in this episode; she co-hosts every episode, so much more exists'),
 'ia_naiomi': dict(item='NaiomiPitreEpisode4-QuickieFlashCast', fname='HNITNEpisode4.mp3', local='dl/ia/NaiomiPitreEpisode4-QuickieFlashCast.mp3',
     seg='seg/NaiomiPitreEpisode4-QuickieFlashCast.json', skip=60,
     title='Naiomi Pitre podcast: "Episode 4 - Quickie Flash Cast" (2008)', speaker='Naiomi Pitre (creator and sole host)', kind='podcast_host_solo',
     lic='CC BY 2.5 (archive.org licenseurl)', licurl='http://creativecommons.org/licenses/by/2.5/', stmt=False,
     minutes=14.99, minutes_note='15.0 min, solo episode (one speaker)'),
}
FS = {
 'fs_pyro': dict(user='pyro13djt', lic='CC0 1.0', licurl='http://creativecommons.org/publicdomain/zero/1.0/', kind='voice_actor_lines',
     speaker='pyro13djt (Freesound uploader; "Its me doing the voice")', page='pyro13djt_331911.html',
     quote='Creative Commons 0 You can copy, modify, distribute and perform the sound, even for commercial purposes, all without the need of asking permission to the author.',
     self_quote=('https://freesound.org/people/pyro13djt/sounds/331911/', 'Me saying "What are you doing?" in a bunch of different tones and styles. ... Its me doing the voice.'),
     cat_min=48.5),
 'fs_shadowisp': dict(user='shadoWisp', lic='CC BY 3.0', licurl='http://creativecommons.org/licenses/by/3.0/', kind='voice_actor_lines',
     speaker='shadoWisp (Freesound uploader; records forum voice requests)', page='shadoWisp_249787.html',
     quote='Attribution 3.0 You are free to share (to copy, distribute and transmit) and to remix (to adapt and modify) as long as you credit the author of the sound.',
     self_quote=('https://freesound.org/people/shadoWisp/sounds/249787/', 'Another forum request, voicing a female protagonist for an RPG.'),
     cat_min=24.0),
 'fs_ame': dict(user='AmeAngelofSin', lic='CC BY 4.0', licurl='https://creativecommons.org/licenses/by/4.0/', kind='voice_actor_lines',
     speaker='AmeAngelofSin (Freesound uploader; voice actor taking commissions)', page='AmeAngelofSin_345048.html',
     quote='Attribution 4.0 You are free to share (to copy, distribute and transmit) and to remix (to adapt and modify) as long as you credit the author of the sound.',
     self_quote=('https://freesound.org/people/AmeAngelofSin/sounds/345048/', 'If you use my samples please be sure to credit me as well as give a link to either the sample used or my freesound.org profile, thank you in advance! Want to commission me?'),
     cat_min=95.7),
}
os.makedirs('samples', exist_ok=True)
out = []
for cid, m in IA.items():
    wav = f'samples/{cid}.wav'; shutil.copy2(f'work/{cid}.wav', wav)
    orig = f'samples/{cid}_orig.mp3'; shutil.copy2(m['local'], orig)
    d, sr, ch = probe(wav); od = probe(orig)[0]
    meta = json.load(open(f"web/ia_meta_{m['item']}.json"))
    iasha1 = [f.get('sha1') for f in meta['files'] if f['name'] == m['fname']][0]
    e = {'id': cid, 'kind': m['kind'], 'collection': 'Internet Archive (archive.org)', 'title': m['title'], 'speaker_label': m['speaker'],
         'item_page': f"https://archive.org/details/{m['item']}",
         'url': f"https://archive.org/download/{m['item']}/{m['fname'].replace(' ', '%20')}",
         'licence': m['lic'], 'licence_url': m['licurl'], 'licence_evidence': ia_ev(m['item'], m['stmt'], m['licurl']),
         'retrieved': RET, 'original_file': './find_acting/' + orig, 'original_sha256': sha(orig),
         'original_sha1_matches_archive': sha1(orig) == iasha1, 'original_duration_s': od,
         'sample_wav': './find_acting/' + wav, 'sample_sha256': sha(wav), 'sample_duration_s': d,
         'sample_cut': {'method': 'up to 12 longest single-speaker runs after %d s, each trimmed (start+0.2 s, max 14 s), silence-trimmed, joined in time order until 40 s' % m['skip'],
                        'candidate_segments_start_dur_s': seg_list(m['local'], m['seg'], m['skip']), 'format': f'{sr} Hz, {ch} ch, PCM16'},
         'minutes_available_solo': m['minutes'], 'minutes_note': m['minutes_note'], 'screen_summary': summ[cid]}
    out.append(e)
man = json.load(open('dl/fs_manifest.json'))
for cid, m in FS.items():
    wav = f'samples/{cid}.wav'; shutil.copy2(f'work/{cid}.wav', wav)
    od = f'samples/{cid}_orig'; os.makedirs(od, exist_ok=True)
    files = []
    for x in man[cid]:
        p = os.path.join(od, os.path.basename(x['file'])); shutil.copy2(x['file'], p)
        files.append({'sound_id': x['id'], 'title': x['title'], 'page': x['page'], 'download_url': x['url'], 'file': './find_acting/' + p,
                      'sha256': sha(p), 'duration_s': probe(p)[0]})
    d, sr, ch = probe(wav)
    tot = round(sum(f['duration_s'] for f in files), 1)
    e = {'id': cid, 'kind': m['kind'], 'collection': 'Freesound', 'title': f"{len(files)} voice clips by {m['user']}", 'speaker_label': m['speaker'],
         'url': f"https://freesound.org/people/{m['user']}/", 'licence': m['lic'], 'licence_url': m['licurl'],
         'licence_evidence': [{'url': files[0]['page'] if m['page'].endswith(files[0]['sound_id'] + '.html') else 'https://freesound.org/people/%s/sounds/%s/' % (m['user'], m['page'].split('_')[-1][:-5]), 'quote': m['quote']},
                              {'url': m['self_quote'][0], 'quote': m['self_quote'][1]}],
         'retrieved': RET, 'original_files': files, 'original_note': 'Freesound HQ previews (128 kbps MP3 transcodes); full-quality originals need a login',
         'original_duration_s': tot, 'sample_wav': './find_acting/' + wav, 'sample_sha256': sha(wav), 'sample_duration_s': d,
         'sample_cut': {'method': 'clips in listed order, each silence-trimmed, pauses > 0.45 s shortened, first 40 s', 'format': f'{sr} Hz, {ch} ch, PCM16'},
         'minutes_available_solo': round(tot / 60, 2), 'minutes_note': f"{round(tot/60,1)} min downloaded; the uploader's whole {m['lic']} catalogue is about {m['cat_min']} min (mixed speech and non-speech)",
         'screen_summary': summ[cid]}
    out.append(e)
json.dump(out, open('candidates.json', 'w'), indent=1, ensure_ascii=False)
for e in out:
    print(e['id'], e['sample_duration_s'], e['sample_cut']['format'], e['minutes_available_solo'], e.get('original_sha1_matches_archive'), e['licence_evidence'][0]['url'])
