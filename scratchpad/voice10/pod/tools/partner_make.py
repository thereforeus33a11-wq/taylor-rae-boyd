"""Make the male timbre partner's clean 24 kHz clips from VCTK 0.92 FLACs (dl-env, run with -I).
  python -I partner_make.py SPK VCTK_DIR OUT_DIR [mic2|mic1]   (mic2 = MKH 800, default: cleaner, see mic_compare.py)
Processing (as the source dataset): soxr 48k->24k, 4th-order 60 Hz high-pass (zero-phase), 10 ms fades per sentence.
OUT_DIR/sents/<spk>_<nnn>.wav : every usable sentence, -20 LUFS, peak <= -1 dBFS (single sentences, 24 kHz mono 16-bit).
OUT_DIR/clips/<spk>_c01..c10.wav: 10 reference clips of about 8-12 s, each 3-4 consecutive sentences (from sentence 025 on)
joined with 0.30 s of silence, then -20 LUFS, peak <= -1 dBFS.  manifest.json lists text, sources and sha256."""
import glob, hashlib, json, os, re, sys
import numpy as np, soundfile as sf, soxr, pyloudnorm as pyln
from scipy.signal import butter, sosfiltfilt
SPK, VD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MIC = sys.argv[4] if len(sys.argv) > 4 else 'mic2'
SR = 24000
os.makedirs(f'{OUT}/sents', exist_ok=True); os.makedirs(f'{OUT}/clips', exist_ok=True)
sos = butter(4, 60, 'highpass', fs=SR, output='sos')
meter = pyln.Meter(SR)


def fade(x, ms=10):
    n = int(SR * ms / 1000); r = np.linspace(0, 1, n); x = x.copy(); x[:n] *= r; x[-n:] *= r[::-1]; return x


def level(x, lufs=-20.0, peak_db=-1.0):
    L = meter.integrated_loudness(x)
    y = x * 10 ** ((lufs - L) / 20)
    pk = np.abs(y).max(); lim = 10 ** (peak_db / 20)
    if pk > lim: y = y * lim / pk
    return y, L


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


rows = []
for f in sorted(glob.glob(f'{VD}/wav48_silence_trimmed/{SPK}/{SPK}_*_{MIC}.flac')):
    n = re.search(r'_(\d+)_mic[12]', f).group(1)
    t = f'{VD}/txt/{SPK}/{SPK}_{n}.txt'
    if not os.path.exists(t): continue
    x, sr0 = sf.read(f, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    raw_peak = float(np.abs(x).max())
    y = soxr.resample(x, sr0, SR, quality='VHQ')
    y = fade(sosfiltfilt(sos, y))
    dur = len(y) / SR
    rows.append({'n': n, 'src': os.path.relpath(f, VD), 'src_sha256': sha(f), 'text': open(t).read().strip(), 'y': y,
                 'dur': dur, 'raw_peak': raw_peak, 'clipped': raw_peak >= 0.999})
print(SPK, 'sentences', len(rows), 'total', round(sum(r['dur'] for r in rows) / 60, 2), 'min', flush=True)
man = {'speaker': SPK, 'mic': MIC, 'sr': SR, 'processing': __doc__.split('\n', 2)[2].strip(), 'sents': [], 'clips': []}
for r in rows:
    if r['dur'] < 1.0 or r['clipped']: continue
    y, L = level(r['y'])
    p = f"{OUT}/sents/{SPK}_{r['n']}.wav"; sf.write(p, y.astype(np.float32), SR, subtype='PCM_16')
    man['sents'].append({'id': f"{SPK}_{r['n']}", 'file': p, 'text': r['text'], 'dur_s': round(r['dur'], 3), 'src': r['src'],
                         'src_sha256': r['src_sha256'], 'loudness_in_lufs': round(L, 1), 'sha256': sha(p)})
good = [r for r in rows if int(r['n']) >= 25 and not r['clipped'] and 1.5 <= r['dur'] <= 6.0]
gap = np.zeros(int(0.30 * SR))
i = 0; k = 0
while k < 10 and i < len(good):
    grp = []; tot = 0.0
    while i < len(good) and tot < 8.0:
        grp.append(good[i]); tot += good[i]['dur'] + 0.3; i += 1
    if tot - 0.3 > 12.5 or tot - 0.3 < 8.0: continue
    parts = []
    for j, r in enumerate(grp): parts += ([gap] if j else []) + [r['y']]
    y, L = level(np.concatenate(parts))
    k += 1; cid = f'{SPK}_c{k:02d}'; p = f'{OUT}/clips/{cid}.wav'
    sf.write(p, y.astype(np.float32), SR, subtype='PCM_16')
    man['clips'].append({'id': cid, 'file': p, 'dur_s': round(len(y) / SR, 3), 'text': ' '.join(r['text'] for r in grp),
                         'sentences': [r['n'] for r in grp], 'srcs': [r['src'] for r in grp], 'sha256': sha(p)})
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
print('sents written', len(man['sents']), 'clips', len(man['clips']), [c['dur_s'] for c in man['clips']], 'PARTNER-DONE', flush=True)
