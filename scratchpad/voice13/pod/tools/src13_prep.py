"""Round-13 sources (help venv, CPU; -I). Input: VCTK 0.92 members fetched by vctk_fetch.py into sources/vctk
(wav48_silence_trimmed/<spk>/*_mic1.flac + txt). For each speaker: 24 kHz mono WAV per sentence (>= 2.0 s, id >= 025),
Praat F0 median -> sources/<spk>/manifest.json. Then:
  prompts: p345hi = round-10 mkprompt10.py method rebuilt from voice10/partner/manifest.json (his 12 highest-pitched
           sentences >= 2 s from 025 on, 80 ms gaps, first 10 s, WORLD +2.0 st) -> bank13/prompts/p345hi.wav
           p227hi = the same method on p227 -> bank13/prompts/p227hi.wav
  D voice reference: p227 sentences nearest his median F0, joined (80 ms gaps) to 8-12 s -> bank13/prompts/D_ref.wav (+ text)
  calibration halves: p294, p311, p318: two halves of 5 sentences each (0.6 s gaps) -> sources/calib/<spk>_h1/h2.wav
  meter clips: 3 sentences per speaker joined -> sources/meter/<spk>_3.wav
Speaker-info lines and member sha256 go to sources/PROVENANCE13_pod.json."""
import json, os, re, sys, glob, hashlib
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
import numpy as np, soundfile as sf, librosa, pyworld as pw, parselmouth
SR = 24000; VC = f'{SRC}/vctk'
SI = open(glob.glob(f'{SRC}/vctk_meta/**/speaker-info.txt', recursive=True)[0]).read()
SPK = sys.argv[1:] or ['p227', 'p294', 'p311', 'p318']
prov = {'speaker_info_sha256': hashlib.sha256(SI.encode()).hexdigest(), 'speakers': {}}
man = {}
for spk in SPK:
    rows = []
    for fl in sorted(glob.glob(f'{VC}/wav48_silence_trimmed/{spk}/{spk}_*_mic1.flac')):
        sid = re.search(r'_(\d+)_mic', fl).group(1)
        if int(sid) < 25: continue
        tx = f'{VC}/txt/{spk}/{spk}_{sid}.txt'
        if not os.path.exists(tx): continue
        x, _ = librosa.load(fl, sr=SR); x, _ = librosa.effects.trim(x, top_db=35)
        if len(x) < 2.0 * SR: continue
        od = f'{SRC}/{spk}/sents'; os.makedirs(od, exist_ok=True)
        o = f'{od}/{spk}_{sid}.wav'; pk = float(np.abs(x).max()); x = x * (0.95 / pk) if pk > 0.95 else x
        sf.write(o, x.astype(np.float32), SR, subtype='PCM_16')
        f0, _ = f0_median(o)
        rows.append({'id': f'{spk}_{sid}', 'file': o, 'text': open(tx).read().strip(), 'dur_s': round(len(x) / SR, 2), 'f0_median': round(f0, 1)})
    man[spk] = rows
    line = [l for l in SI.splitlines() if re.match(rf'^{spk}\b', l)]
    prov['speakers'][spk] = {'speaker_info_line': line[0] if line else None, 'n_sents': len(rows),
                             'f0_median_of_sents': round(float(np.median([r['f0_median'] for r in rows])), 1) if rows else None}
    json.dump(rows, open(f'{SRC}/{spk}/manifest.json', 'w'), indent=1)
    print(spk, prov['speakers'][spk], flush=True)
gap = np.zeros(int(0.08 * SR), dtype=np.float32)
os.makedirs(f'{BANK}/prompts', exist_ok=True)


def join(files, cap=10.0):
    a = np.concatenate(sum([[librosa.load(p, sr=SR)[0], gap] for p in files], []))
    return a[:int(cap * SR)].astype(np.float32)


def hi_prompt(rows, name, st=2.0):
    rr = sorted([r for r in rows if r['dur_s'] >= 2.0 and r['f0_median'] > 0], key=lambda r: -r['f0_median'])[:12]
    raw = join([r['file'] for r in rr])
    y = world_shift(raw, SR, st, 1.0)
    sf.write(f'{BANK}/prompts/{name}.wav', y.astype(np.float32), SR, subtype='PCM_16')
    return {'sents': [r['id'] for r in rr], 'world_st': st, 'f0_after': round(f0_median(f'{BANK}/prompts/{name}.wav')[0], 1)}


p345 = []
for s in json.load(open(f'{V10}/partner/manifest.json'))['sents']:
    if s['dur_s'] < 2.0 or int(s['id'].split('_')[1]) < 25: continue
    p345.append({'id': s['id'], 'file': s['file'], 'text': s['text'], 'dur_s': s['dur_s'], 'f0_median': round(f0_median(s['file'])[0], 1)})
prov['prompts'] = {'p345hi': hi_prompt(p345, 'p345hi')}
if 'p227' in man:
    prov['prompts']['p227hi'] = hi_prompt(man['p227'], 'p227hi')
    rows = man['p227']; med = np.median([r['f0_median'] for r in rows])
    near = sorted(rows, key=lambda r: abs(np.log(r['f0_median'] / med)))
    pick, tot = [], 0.0
    for r in near:
        if tot >= 8.5: break
        if tot + r['dur_s'] > 12.0: continue
        pick.append(r); tot += r['dur_s'] + 0.08
    a = join([r['file'] for r in pick], cap=12.0)
    sf.write(f'{BANK}/prompts/D_ref.wav', a, SR, subtype='PCM_16')
    f = np.array([r['f0_median'] for r in rows])
    prov['D_ref'] = {'sents': [r['id'] for r in pick], 'text': ' '.join(r['text'] for r in pick), 'dur_s': round(len(a) / SR, 2),
                     'p227_f0_p10_p90': [round(float(np.percentile(f, 10)), 1), round(float(np.percentile(f, 90)), 1)],
                     'p227_f0_median': round(float(med), 1)}
os.makedirs(f'{SRC}/calib', exist_ok=True); os.makedirs(f'{SRC}/meter', exist_ok=True)
g6 = np.zeros(int(0.6 * SR), dtype=np.float32)
for spk, rows in man.items():
    rr = [r for r in rows if 2.5 <= r['dur_s'] <= 6.0]
    a = np.concatenate([librosa.load(r['file'], sr=SR)[0] for r in rr[:3]])
    sf.write(f'{SRC}/meter/{spk}_3.wav', a, SR, subtype='PCM_16')
    if spk in ('p294', 'p311', 'p318'):
        for h, part in (('h1', rr[3:8]), ('h2', rr[8:13])):
            a = np.concatenate(sum([[librosa.load(r['file'], sr=SR)[0], g6] for r in part], [])[:-1])
            sf.write(f'{SRC}/calib/{spk}_{h}.wav', a, SR, subtype='PCM_16')
        prov['speakers'][spk]['calib_sents'] = {'h1': [r['id'] for r in rr[3:8]], 'h2': [r['id'] for r in rr[8:13]]}
    prov['speakers'][spk]['meter_clip_sents'] = [r['id'] for r in rr[:3]]
json.dump(prov, open(f'{SRC}/PROVENANCE13_pod.json', 'w'), indent=1)
print('SRC13-DONE', flush=True)
