"""Local side of the bake-off: rebuild joined wavs (0.45 s gaps, like design.py), blind copies, key, unblind, meter.
Usage: python post.py   (reads voice3/bake/x/aud16/*_l<i>.wav and aud/meta.json from the extracted pod archive)"""
import json, os, re, glob, random, shutil, sys
import numpy as np, soundfile as sf
V3 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice3'
X = f'{V3}/bake/x'                     # extracted archive (untrusted data dir: read only)
BAKE, BLIND = f'{V3}/bake', f'{V3}/blind'
LJ = json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voicepick/r5/design/lines.json'))
meta = {}
for f in sorted(glob.glob(f'{X}/aud/meta*.json')): meta.update(json.load(open(f)))
ids = sorted({re.sub(r'_l\d+\.wav$', '', os.path.basename(f)) for f in glob.glob(f'{X}/aud16/*_l[0-9].wav')})
ids = [i for i in ids if i in meta and len(glob.glob(f'{X}/aud16/{i}_l[0-9].wav')) == 7]
os.makedirs(f'{BAKE}/aud', exist_ok=True)
json.dump(LJ, open(f'{BAKE}/aud/lines.json', 'w'), indent=1)
for i in ids:
    ws = []
    for k in range(7):
        a, sr = sf.read(f'{X}/aud16/{i}_l{k}.wav', dtype='int16')
        shutil.copyfile(f'{X}/aud16/{i}_l{k}.wav', f'{BAKE}/aud/{i}_l{k}.wav')
        ws.append(a)
    gap = np.zeros(int(sr * 0.45), dtype=np.int16)
    sf.write(f'{BAKE}/aud/{i}.wav', np.concatenate([np.concatenate([w, gap]) for w in ws]), sr, subtype='PCM_16')
rng = random.Random(int.from_bytes(os.urandom(8), 'big'))
order = ids[:]; rng.shuffle(order)
if os.path.isdir(BLIND): shutil.rmtree(BLIND)
os.makedirs(BLIND)
json.dump(LJ, open(f'{BLIND}/lines.json', 'w'), indent=1)
key, unb = {}, {}
for n, i in enumerate(order):
    b = f'b{n:02d}'
    shutil.copyfile(f'{BAKE}/aud/{i}.wav', f'{BLIND}/{b}.wav')
    for k in range(7): shutil.copyfile(f'{BAKE}/aud/{i}_l{k}.wav', f'{BLIND}/{b}_l{k}.wav')
    key[b] = f'{BLIND}/{b}.wav'
    m = meta[i]; r = m['ref']
    method = 'A' if i.startswith('A_') else 'B'
    unb[b] = {'audition': i, 'method': method, 'model': r.get('model'), 'variant': r.get('variant'),
              'seed': r.get('seed', r.get('batch_seed')), 'draw': r.get('k'), 'text_kind': r.get('text_kind'),
              'instruct': r.get('instruct'), 'lines_1_6': m.get('clone'), 'timbre_ref': r.get('timbre_ref'),
              'l0_f0_hz': r.get('f0'), 'l0_bland': r.get('bland'), 'l0_wer': r.get('wer'),
              'psola_shift_st': r.get('shift_st', 0.0), 'line_wers': [x['wer'] for x in m.get('lines_info', [])] or None,
              'bake_wav': f'{BAKE}/aud/{i}.wav'}
json.dump(dict(sorted(key.items())), open(f'{V3}/key_blind.json', 'w'), indent=1)
json.dump(dict(sorted(unb.items())), open(f'{V3}/unblind.json', 'w'), indent=1, ensure_ascii=False)
print(len(ids), 'auditions ->', BLIND)
