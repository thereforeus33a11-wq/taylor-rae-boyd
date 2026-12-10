"""Decode the packed gruff MP3 and the gruff part of ALL_V12.mp3, cut full / lines 1-5 / lines 6-10 / each line
(same layout and cut rule as verify_gates/tools/sim_pack12.py), write 16-bit 44.1 kHz WAVs to OUT for the youth meter."""
import sys, subprocess, json
import numpy as np
import soundfile as sf

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12'
OUT = sys.argv[1]
SR, GAP = 44100, 0.6
lens = [sf.info(f'{S}/build_gruff/G_noflat/l{n}.wav').frames for n in range(10)]


def dec(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], capture_output=True)
    assert r.returncode == 0 and not r.stderr.strip(), r.stderr
    return np.frombuffer(r.stdout, dtype='<f4').copy()


starts, pos = [], 0
for n in range(10):
    starts.append(int(round(pos * SR / 24000))); pos += lens[n] + int(round(24000 * GAP))
ends = [starts[n] + int(round(lens[n] * SR / 24000)) for n in range(10)]

single = dec(f'{S}/listen/Taylor_v12_gruff_did_not_pass.mp3')
allv = dec(f'{S}/listen/ALL_V12.mp3')
chime_len = 4851 + 1764 + 7056
off = SR + chime_len + SR // 2
seg = allv[off:off + len(single)]
# alignment check of the ALL_V12 gruff part against the single file
c = float(np.dot(seg, single[:len(seg)]) / (np.linalg.norm(seg) * np.linalg.norm(single[:len(seg)]) + 1e-12))
lagc = {}
for lag in range(-50, 51):
    a = allv[off + lag:off + lag + len(single)]
    lagc[lag] = float(np.dot(a, single[:len(a)]) / (np.linalg.norm(a) * np.linalg.norm(single[:len(a)]) + 1e-12))
best = max(lagc, key=lagc.get)
info = {'single_s': round(len(single) / SR, 3), 'all_v12_s': round(len(allv) / SR, 3), 'all_gruff_start_s': round(off / SR, 3),
        'corr_all_part_vs_single_lag0': round(c, 5), 'best_lag_samples': best, 'best_corr': round(lagc[best], 5),
        'level_all_part_vs_single_db': round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) / np.sqrt(np.mean(single[:len(seg)] ** 2)))), 2)}
for tag, y in (('G', single), ('ALLG', allv[off + best:off + best + ends[9] + 1])):
    if tag == 'G':
        sf.write(f'{OUT}/{tag}_full_44k.wav', y, SR, subtype='PCM_16')
    else:
        sf.write(f'{OUT}/{tag}_full_44k.wav', y[:ends[9]], SR, subtype='PCM_16')
    sf.write(f'{OUT}/{tag}_h1_44k.wav', y[starts[0]:ends[4]], SR, subtype='PCM_16')
    sf.write(f'{OUT}/{tag}_h2_44k.wav', y[starts[5]:ends[9]], SR, subtype='PCM_16')
    for n in range(10):
        sf.write(f'{OUT}/{tag}_l{n + 1:02d}_44k.wav', y[starts[n]:ends[n]], SR, subtype='PCM_16')
print(json.dumps(info))
