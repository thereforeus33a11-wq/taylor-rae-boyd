"""voice9 JUDGE: build the blind judge clips (local, CPU).
Every clip: mono, 24 kHz, 16-bit, loudness matched by RMS of voiced frames to the same level, so level does not bias the judges.
Names are random codes; the code -> subject key is written to unblind.json, which the judge script never reads."""
import json, os, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice9/judge'; C = f'{J}/clips'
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


def cut_near(w, t, win=4.0):
    """index of the quietest 0.2 s frame within +-win s of t."""
    fr = int(0.2 * SR); a = int((t - win) * SR); b = int((t + win) * SR)
    seg = w[a:b]; n = len(seg) // fr
    e = np.mean(seg[:n * fr].reshape(n, fr) ** 2, 1)
    return a + int(np.argmin(e)) * fr + fr // 2


B = f'{S}/voice9/build_light'
subjects = {}
for v in ('light_d85_U', 'light_d87_C'):
    L = [load(f'{B}/{v}/l{i:02d}.wav') for i in range(1, 11)]
    subjects[f'{v}|h1'] = join(L[:5]); subjects[f'{v}|h2'] = join(L[5:]); subjects[f'{v}|full'] = join(L)
subjects['anchor_her|full'] = load(f'{S}/voice8/lineup/Voice_02.mp3')
A = load(f'{S}/voice7/listen/A_gmod2-mod_voxcpm2_all_moods.wav')
k = cut_near(A, len(A) / SR / 2)
subjects['old_A|h1'] = A[:k]; subjects['old_A|full'] = A

rng = random.Random(9208)
codes = set()
key = {}
for name in subjects:
    while True:
        c = 'clip_' + ''.join(rng.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(5))
        if c not in codes: codes.add(c); break
    w = level(subjects[name].astype(np.float32))
    sf.write(f'{C}/{c}.wav', w, SR, subtype='PCM_16')
    key[c] = {'subject': name, 'dur_s': round(len(w) / SR, 2)}
json.dump(key, open(f'{J}/unblind.json', 'w'), indent=1)
for c, d in key.items(): print(c, d)
