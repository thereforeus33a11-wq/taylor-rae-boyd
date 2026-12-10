"""voice11 JUDGE (pod copy, for the youth meter only): rebuild the same blind clips on the pod from the same files; sha256 must match the local clips.
voice11 JUDGE: build the blind judge clips (local, CPU). Round-10 make_clips.py method.
Every clip: mono, 24 kHz, 16-bit, loudness matched by the RMS of active 20 ms frames to -23 dB, so level does not bias the judges.
Names are random codes; the code -> subject key is written to unblind.json, which the judge script never reads.
Parts: h1 = lines 1-5, h2 = lines 6-10, full = all 10 (0.6 s gaps). Anchor: her own speech (lineup Voice 02), full."""
import json, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
J = '/workspace/taylor/voice11/judge'; CL = f'{J}/clips'; os.makedirs(CL, exist_ok=True)
CP = json.load(open(f'{J}/cands_pod.json'))
ANCHOR_HER = f'{J}/anchor/Voice_02.mp3'
SR = 24000


def load(p):
    with tempfile.TemporaryDirectory() as t:
        o = f'{t}/x.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', o], check=True)
        w, _ = sf.read(o, dtype='float32')
    return w


def level(w, target_db=-23.0):
    fr = int(0.02 * SR); n = len(w) // fr
    e = 10 * np.log10(np.mean(w[:n * fr].reshape(n, fr) ** 2, 1) + 1e-12)
    act = e[e > e.max() - 35]
    g = 10 ** ((target_db - 10 * np.log10(np.mean(10 ** (act / 10)))) / 20)
    w = w * g; pk = np.abs(w).max()
    return w * (0.89 / pk) if pk > 0.89 else w


def join(ws, gap=0.6):
    z = np.zeros(int(gap * SR), np.float32); out = []
    for w in ws: out += [w, z]
    return np.concatenate(out[:-1])


subjects = {}
for v in CP:
    L = [load(p) for p in CP[v]['files']]
    subjects[f'{v}|h1'] = join(L[:5]); subjects[f'{v}|h2'] = join(L[5:]); subjects[f'{v}|full'] = join(L)
subjects['anchor_her|full'] = load(ANCHOR_HER)

rng = random.Random(111208)
names = list(subjects); rng.shuffle(names)
codes = set(); key = {}
for name in names:
    while True:
        c = 'clip_' + ''.join(rng.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(5))
        if c not in codes: codes.add(c); break
    w = level(subjects[name].astype(np.float32))
    sf.write(f'{CL}/{c}.wav', w, SR, subtype='PCM_16')
    key[c] = {'subject': name, 'dur_s': round(len(w) / SR, 2)}
json.dump(key, open(f'{J}/unblind.json', 'w'), indent=1)
print(len(key), 'clips')
