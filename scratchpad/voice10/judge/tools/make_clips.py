"""voice10 JUDGE: build the blind judge clips (local, CPU).
Every clip: mono, 24 kHz, 16-bit, loudness matched by the RMS of active 20 ms frames to -23 dB, so level does not bias the judges.
Names are random codes; the code -> subject key is written to unblind.json, which the judge script never reads.
Variants: h1 = lines 1-5, h2 = lines 6-10, full = all 10 (0.6 s gaps). Anchors: her own speech (lineup Voice 02),
round 9 Taylor A montage, the blend partner (VCTK p345, three read sentences)."""
import json, random, subprocess, tempfile
import numpy as np, soundfile as sf

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice10/judge'; C = f'{J}/clips'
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


V = {
    'shift_p7f86': [f'{S}/voice10/build_shift/shift_p7f86/l{i:02d}.wav' for i in range(1, 11)],
    'shift_post7f86': [f'{S}/voice10/build_shift/shift_post7f86/l{i:02d}.wav' for i in range(1, 11)],
    'shift_p8f83': [f'{S}/voice10/build_shift/shift_p8f83/l{i:02d}.wav' for i in range(1, 11)],
    'blend_vox50': [f'{S}/voice10/build_blend/blend_vox50/l{i}.wav' for i in range(10)],
    'blend_cbx40': [f'{S}/voice10/build_blend/blend_cbx40/l{i}.wav' for i in range(10)],
    'blend_vox50f': [f'{S}/voice10/build_blend/blend_vox50f/l{i}.wav' for i in range(10)],
}
subjects = {}
for v, fs in V.items():
    L = [load(f) for f in fs]
    subjects[f'{v}|h1'] = join(L[:5]); subjects[f'{v}|h2'] = join(L[5:]); subjects[f'{v}|full'] = join(L)
subjects['anchor_her|full'] = load(f'{S}/voice8/lineup/Voice_02.mp3')
subjects['anchor_taylorA_r9|full'] = load(f'{S}/voice9/listen/Taylor_A.mp3')
subjects['anchor_partner|full'] = load(f'{S}/voice10/partner/meter_clips/p345_concat3.wav')

rng = random.Random(100812)
names = list(subjects); rng.shuffle(names)
codes = set(); key = {}
for name in names:
    while True:
        c = 'clip_' + ''.join(rng.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(5))
        if c not in codes: codes.add(c); break
    w = level(subjects[name].astype(np.float32))
    sf.write(f'{C}/{c}.wav', w, SR, subtype='PCM_16')
    key[c] = {'subject': name, 'dur_s': round(len(w) / SR, 2)}
json.dump(key, open(f'{J}/unblind.json', 'w'), indent=1)
for c, d in key.items(): print(c, d)
