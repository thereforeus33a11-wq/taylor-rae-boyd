"""Collect screen_judge results for GLOBE_V2 speakers, pick candidates, write the pool and provenance.
venv/bin/python -I tools/finalize.py <judge_out.json> [<judge_out.json> ...]
Writes: candidates.json, SOUTHERN_POOL.json, SOURCES_globe.json, samples/<id>.wav + samples/<id>_original/ for kept candidates,
and work/judged.tsv (every judged id)."""
import json, os, sys, shutil, hashlib, time, re
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
idx = json.load(open('work/index.json')); dup = json.load(open('work/dupes.json'))['groups']
group_of = {s: g for g in dup for s in g}
pre = {f[:-5]: json.load(open(f'work/pre/{f}'))['summary'] for f in os.listdir('work/pre')}
res = {}
for f in sys.argv[1:]: res.update(json.load(open(f)))
URL = 'https://huggingface.co/datasets/MushanW/GLOBE_V2'
LIC = {'licence': 'CC0-1.0',
       'licence_evidence': 'Dataset card YAML header: "license: cc0-1.0"; Hub API: tags include "license:cc0-1.0" '
                           '(https://huggingface.co/datasets/MushanW/GLOBE_V2, README sha256 '
                           'c95b8fd7e8eaa197c0add25cbc511d174bb0362c123cbc2d9c95cb3cba6007af, repo sha '
                           'ff1d667d02492b92f6c019c2c35b2db04e61a077). Card: "source_datasets: mozilla-foundation/common_voice_14_0"; '
                           'Upstream Common Voice card (https://huggingface.co/datasets/legacy-datasets/common_voice): '
                           '"Licensing Information: Public Domain, CC-0" and "You agree to not attempt to determine the identity '
                           'of speakers in the Common Voice dataset." We never try to identify anyone.',
       'licence_url': URL}
SOUTH = re.compile(r'south|texa|appalach|drawl|gulf|louisian|georgia|carolin|tennessee|alabama|mississ|kentuck|arkans|oklahom|'
                   r'cajun|dixie|rural', re.I)
KEYS = ['southern_us', 'native_rural_texan', 'liveliness', 'natural_talking', 'expressiveness', 'recording_quality']


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


judged = []
for k, s in res.items():
    if not k.endswith('|summary') or not s.get('n'): continue
    spk = k.split('|')[0]
    ages = [float(a) for a in s['age'] if isinstance(a, (int, float)) or str(a).replace('.', '').isdigit()]
    g = s['gender']; sp = s['speakers']
    d = {'id': spk, **{x: s[x] for x in KEYS}, 'age_est': round(float(np.mean(ages)), 1) if ages else None,
         'gender_votes': g, 'speakers_votes': sp, 'accent_heard': s['accent_heard'], 'famous': s['famous'],
         'put_on_yes': s['put_on_yes'], 'voice': s['voice'], 'n_models': s['n'],
         'south_votes': sum(bool(SOUTH.search(str(a))) and not re.search(r'south(ern)? (africa|england)|south african', str(a), re.I)
                            for a in s['accent_heard'])}
    d['rank_score'] = round(d['southern_us'] + d['native_rural_texan'] + d['liveliness'] + d['natural_talking']
                            + 0.5 * d['recording_quality'], 2)
    d['female'] = sum(str(x).lower() == 'female' for x in g) >= 2
    d['one_speaker'] = sum(str(x).strip() in ('1', '1.0') for x in sp) >= 2
    m = idx[spk]; d['label'] = {'speaker_id': spk, 'accent': m['acc'], 'age': m['age'], 'gender': m['gender']}
    d['minutes_globe_id'] = round(m['dur'] / 60, 2)
    d['duplicate_ids'] = [x for x in group_of.get(spk, []) if x != spk]
    p = pre.get(spk, {}); d['prescreen'] = {k2: p.get(k2) for k2 in ('price_n', 'price_median_dF2', 'price_share_flat',
                                                                       'pen_minus_pin_F1', 'f0_median', 'f0_sd_st')}
    judged.append(d)
judged.sort(key=lambda d: -d['rank_score'])
cols = ['id', 'rank_score'] + KEYS + ['age_est', 'south_votes', 'female', 'one_speaker', 'minutes_globe_id']
with open('work/judged.tsv', 'w') as o:
    o.write('\t'.join(cols + ['accent_heard', 'famous']) + '\n')
    for d in judged: o.write('\t'.join(str(d[c]) for c in cols) + '\t' + ' | '.join(map(str, d['accent_heard'])) + '\t' + str(d['famous']) + '\n')

FLOOR = float(os.environ.get('SOUTH_FLOOR', '4'))
elig = [d for d in judged if d['female'] and d['one_speaker'] and d['age_est'] and 18 <= d['age_est'] <= 40 and not d['famous']
        and d['minutes_globe_id'] >= 2 and d['southern_us'] >= FLOOR]
keep, seen = [], set()
for d in elig:
    grp = set(group_of.get(d['id'], [d['id']]))
    if grp & seen: continue
    seen |= grp; keep.append(d)
    if len(keep) == 8: break

pool = [d for d in judged if d['southern_us'] >= 5 and d['south_votes'] >= 2 and d['one_speaker']]
possible = [d for d in judged if d not in pool and d['southern_us'] >= 2.5 and d['south_votes'] >= 1 and d['one_speaker']]
today = time.strftime('%Y-%m-%d')
os.makedirs('samples', exist_ok=True)
sources = []
for d in keep:
    spk = d['id']; src = f'work/screen/{spk}.wav'; dst = f'samples/{spk}.wav'
    shutil.copy(src, dst); shutil.copy(f'work/screen/{spk}.clips.json', f'samples/{spk}.clips.json')
    od = f'samples/{spk}_original'
    if not os.path.isdir(od): shutil.copytree(f'work/full/{spk}' if os.path.isdir(f'work/full/{spk}') else f'dl/{spk}', od)
    rt = json.load(open('work/judge_retest.json')).get(f'{spk}_b|summary') if os.path.exists('work/judge_retest.json') else None
    if rt: d['retest_other_clips'] = {k2: rt[k2] for k2 in KEYS + ['age', 'gender', 'accent_heard', 'famous', 'speakers']}
    files = sorted(x for x in os.listdir(od) if x.endswith('.flac'))
    secs = sum(sf.info(f'{od}/{x}').duration for x in files)
    d['sample_wav'] = os.path.abspath(dst); d['sample_sha256'] = sha(dst); d['sample_sec'] = round(sf.info(dst).duration, 2)
    d['original_dir'] = os.path.abspath(od); d['original_files'] = len(files); d['original_sec'] = round(secs, 1)
    d['original_sha256'] = {x: sha(f'{od}/{x}') for x in files}
    d.update(LIC); d['url'] = URL; d['retrieved'] = today
    sources.append({'id': f'globe:{spk}', 'kind': 'CC0 dataset (crowd-sourced read speech)', 'dataset': 'MushanW/GLOBE_V2',
                    'url': URL, 'licence': LIC['licence'], 'licence_evidence': LIC['licence_evidence'],
                    'speaker_label': d['label'], 'duplicate_ids_same_recordings': d['duplicate_ids'], 'retrieved': today,
                    'sample': {'path': d['sample_wav'], 'sha256': d['sample_sha256'], 'sec': d['sample_sec']},
                    'original': {'dir': d['original_dir'], 'files': len(files), 'sec': d['original_sec'],
                                 'sha256': d['original_sha256'],
                                 'parquet_rows': [[c['shard'], c['row']] for c in
                                                  json.load(open(f'dl/{spk}/meta.json'))['clips']]},
                    'minutes_available': d['minutes_globe_id'], 'attribution_required': False,
                    'screen_judge': {k2: d[k2] for k2 in KEYS + ['age_est', 'accent_heard', 'famous']}})
json.dump(keep, open('candidates.json', 'w'), indent=1)
json.dump(sources, open('SOURCES_globe.json', 'w'), indent=1)
json.dump({'what': 'GLOBE_V2 (CC0) speaker ids judged Southern US by screen_judge.py (mean southern_us >= 5 and at least 2 of 3 '
                   'models name a Southern accent, one speaker). Seeds the accent fine-tune pool.',
           'licence': LIC, 'retrieved': today,
           'speakers': [{'id': d['id'], 'gender_label': d['label']['gender'], 'age_label': d['label']['age'],
                         'accent_label': d['label']['accent'], 'minutes': d['minutes_globe_id'],
                         'duplicate_ids_same_recordings': d['duplicate_ids'],
                         'evidence': {k2: d[k2] for k2 in ('southern_us', 'native_rural_texan', 'accent_heard', 'south_votes',
                                                           'age_est', 'gender_votes', 'famous')} | {'prescreen': d['prescreen']}}
                        for d in pool],
           'possible_not_counted': [{'id': d['id'], 'gender_label': d['label']['gender'], 'age_label': d['label']['age'],
                                     'minutes': d['minutes_globe_id'], 'duplicate_ids_same_recordings': d['duplicate_ids'],
                                     'why_not_counted': 'only one of three models hears a Southern accent',
                                     'evidence': {k2: d[k2] for k2 in ('southern_us', 'native_rural_texan', 'accent_heard',
                                                                       'south_votes', 'age_est', 'gender_votes')}}
                                    for d in possible]}, open('SOUTHERN_POOL.json', 'w'), indent=1)
print('judged', len(judged), 'eligible', len(elig), 'kept', len(keep), 'pool', len(pool), 'possible', len(possible))
for d in keep: print(d['id'], d['rank_score'], {k2: d[k2] for k2 in KEYS}, d['age_est'], d['accent_heard'])
