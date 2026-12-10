"""Audio-level chain checks: (1) each ref clip is the stated time range of the source; (2) Taylor_A.mp3 = l01..l10 with 0.6 s gaps."""
import json, sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfiltfilt
S = sys.argv[1]; SRC = sys.argv[2]
def dec(path, sr, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-nostdin']
    if ss is not None: cmd += ['-ss', str(ss), '-t', str(t)]
    cmd += ['-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def ncc_best(a, b):
    # best normalized correlation of short b inside longer a
    b = b - b.mean(); a = a - a.mean()
    c = fftconvolve(a, b[::-1], 'valid')
    e = np.sqrt(fftconvolve(a * a, np.ones(len(b)), 'valid').clip(1e-12)) * np.linalg.norm(b)
    r = c / e; i = int(np.argmax(r)); return r[i], i
P = json.load(open(S + '/voice9/listen/PROVENANCE.json'))
sos = butter(4, 60, 'hp', fs=24000, output='sos')
for c in P['segments_used']['reference_clips_for_building']['clips']:
    ref, sr = sf.read(S + '/voice9/data/refs/%s.wav' % c['ref_id']); assert sr == 24000
    if ref.ndim > 1: ref = ref.mean(1)
    pad = 1.0
    seg = dec(SRC, 24000, c['source_start_s'] - pad, c['source_end_s'] - c['source_start_s'] + 2 * pad)
    seg = sosfiltfilt(sos, seg)
    r, i = ncc_best(seg, ref)
    print('REF', c['ref_id'], 'ncc %.4f' % r, 'offset_s %.3f (expect ~%.1f)' % (i / 24000, pad), 'ref_dur %.2f stated %.2f' % (len(ref) / 24000, c['dur_s']))
# Taylor A
parts = []
for k in range(1, 11):
    x, sr = sf.read(S + '/voice9/build_light/light_d85_U/l%02d.wav' % k); assert sr == 24000
    if x.ndim > 1: x = x.mean(1)
    parts.append(x)
    if k < 10: parts.append(np.zeros(int(round(0.6 * 24000))))
cat = np.concatenate(parts)
mont, sr = sf.read(S + '/voice9/build_light/light_d85_U/montage_all10.wav')
if mont.ndim > 1: mont = mont.mean(1)
print('montage sr', sr, 'len_s %.3f' % (len(mont) / sr), 'concat len_s %.3f' % (len(cat) / 24000))
if sr == 24000 and len(mont) == len(cat): print('montage_vs_concat max_abs_diff', float(np.max(np.abs(mont - cat))))
mp3 = dec(S + '/voice9/listen/Taylor_A.mp3', 24000)
print('Taylor_A.mp3 decoded len_s %.3f' % (len(mp3) / 24000))
# align and correlate full
L = min(len(mp3), len(cat))
best = (-1, 0)
for lag in range(-2400, 2401, 1):
    a = mp3[max(lag, 0): max(lag, 0) + L - 2400]; b = cat[max(-lag, 0): max(-lag, 0) + L - 2400]
    n = min(len(a), len(b)); a = a[:n]; b = b[:n]
    r = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
    if r > best[0]: best = (r, lag)
print('Taylor_A.mp3_vs_l01..l10 corr %.4f at lag %d samples' % best)
