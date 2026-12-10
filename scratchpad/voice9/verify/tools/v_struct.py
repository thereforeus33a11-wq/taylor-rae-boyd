"""Verify structure of the listen pack from the MP3 decodes themselves.
- split Taylor_A into lines on the 0.6 s gaps; match each to build_light/light_d85_U/lNN.wav by correlation
- locate the Starting point and Taylor A inside ALL_TAYLOR_VOICES
Usage: python -I v_struct.py
"""
import json, numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice9'
W = f'{S}/verify/work'
B = f'{S}/build_light/light_d85_U'


def load(p):
    x, sr = sf.read(p, dtype='float64', always_2d=True)
    return x.mean(1), sr


def to44(x, sr):
    if sr == 44100: return x
    if sr == 24000: return resample_poly(x, 147, 80)
    if sr == 48000: return resample_poly(x, 147, 160)
    raise ValueError(sr)


def xc_best(a, b):
    """best normalized correlation of b slid over a (a longer). returns (lag, corr)"""
    c = fftconvolve(a, b[::-1], mode='valid')
    e = np.sqrt(fftconvolve(a * a, np.ones(len(b)), mode='valid').clip(1e-12)) * np.linalg.norm(b)
    r = c / e
    i = int(np.argmax(r))
    return i, float(r[i])


out = {}
ta, sr = load(f'{W}/Taylor_A_44k.wav')
assert sr == 44100
# frame energy, 10 ms
hop = 441
fr = np.array([np.sqrt(np.mean(ta[i:i + hop] ** 2) + 1e-20) for i in range(0, len(ta) - hop, hop)])
db = 20 * np.log10(fr)
sil = db < -60
# runs of silence >= 0.45 s
runs = []
i = 0
while i < len(sil):
    if sil[i]:
        j = i
        while j < len(sil) and sil[j]: j += 1
        if (j - i) * 0.01 >= 0.45: runs.append((i * 0.01, j * 0.01))
        i = j
    else:
        i += 1
out['taylor_a_dur_s'] = round(len(ta) / sr, 3)
out['gaps_ge_0.45s'] = [[round(a, 2), round(b, 2)] for a, b in runs]
# match lines by sliding each build line over the decode
lines = []
for n in range(1, 11):
    l, lsr = load(f'{B}/l{n:02d}.wav')
    l44 = to44(l, lsr)
    lag, r = xc_best(ta, l44)
    # gain-matched residual
    seg = ta[lag:lag + len(l44)]
    g = float(np.dot(seg, l44) / np.dot(l44, l44))
    res = seg - g * l44
    snr = 10 * np.log10(np.sum((g * l44) ** 2) / (np.sum(res ** 2) + 1e-20))
    lines.append({'line': n, 'start_s': round(lag / sr, 3), 'end_s': round((lag + len(l44)) / sr, 3), 'dur_s': round(len(l44) / sr, 3),
                  'corr': round(r, 5), 'gain': round(g, 4), 'snr_db_vs_build': round(float(snr), 1), 'build_sr': lsr})
out['lines'] = lines
order_ok = all(lines[i]['start_s'] < lines[i + 1]['start_s'] for i in range(9))
out['order_ok'] = order_ok
cov = sum(x['dur_s'] for x in lines)
out['sum_line_dur_s'] = round(cov, 3)
out['gaps_between_lines_s'] = [round(lines[i + 1]['start_s'] - lines[i]['end_s'], 3) for i in range(9)]
out['lead_s'] = lines[0]['start_s']; out['tail_s'] = round(out['taylor_a_dur_s'] - lines[-1]['end_s'], 3)
# anything outside the matched lines that is not silence?
mask = np.ones(len(ta), bool)
for x in lines:
    mask[int(x['start_s'] * sr):int(x['end_s'] * sr)] = False
outside = ta[mask]
out['outside_lines_rms_dbfs'] = round(float(20 * np.log10(np.sqrt(np.mean(outside ** 2)) + 1e-12)), 1) if len(outside) else None
out['outside_lines_peak_dbfs'] = round(float(20 * np.log10(np.max(np.abs(outside)) + 1e-12)), 1) if len(outside) else None

# ALL_TAYLOR_VOICES
al, asr = load(f'{W}/ALL_TAYLOR_VOICES_44k.wav')
sp, _ = load(f'{W}/Starting_point_Voice02_44k.wav')
lag1, r1 = xc_best(al, sp)
lag2, r2 = xc_best(al, ta)
out['all'] = {'dur_s': round(len(al) / asr, 3), 'start_point_at_s': round(lag1 / asr, 3), 'start_point_corr': round(r1, 5),
              'start_point_end_s': round((lag1 + len(sp)) / asr, 3),
              'taylor_a_at_s': round(lag2 / asr, 3), 'taylor_a_corr': round(r2, 5), 'taylor_a_end_s': round((lag2 + len(ta)) / asr, 3)}
m2 = np.ones(len(al), bool)
m2[lag1:lag1 + len(sp)] = False
m2[lag2:lag2 + len(ta)] = False
rest = al[m2]
# describe the remainder: energy runs
hopa = 441
fra = np.array([np.sqrt(np.mean(al[i:i + hopa] ** 2) + 1e-20) for i in range(0, len(al) - hopa, hopa)])
active = 20 * np.log10(fra) > -50
mk = m2[:len(active) * hopa:hopa][:len(active)]
idx = np.where(active & mk)[0]
segs = []
if len(idx):
    st = idx[0]; pv = idx[0]
    for k in idx[1:]:
        if k != pv + 1:
            segs.append((st * 0.01, (pv + 1) * 0.01)); st = k
        pv = k
    segs.append((st * 0.01, (pv + 1) * 0.01))
out['all']['non_voice_active_segments_s'] = [[round(a, 2), round(b, 2)] for a, b in segs]
# chime: dominant frequencies of those segments
ch = []
for a, b in segs:
    x = al[int(a * asr):int(b * asr)]
    if len(x) < 1024: continue
    X = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f = np.fft.rfftfreq(len(x), 1 / asr)
    top = f[np.argsort(X)[-3:]]
    ch.append({'seg': [round(a, 2), round(b, 2)], 'top_freqs_hz': sorted(round(float(v), 1) for v in top),
               'spectral_flatness': round(float(np.exp(np.mean(np.log(X + 1e-12))) / (np.mean(X) + 1e-12)), 4)})
out['all']['chimes'] = ch
print(json.dumps(out, indent=1))
json.dump(out, open(f'{S}/verify/struct.json', 'w'), indent=1)
