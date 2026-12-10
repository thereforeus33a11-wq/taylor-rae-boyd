"""Build a 20-30 s lineup sample of one GLOBE_V2 speaker from her liveliest clean clips. Audio stays in RAM; only the
final WAV and a small JSON are written.
python -I -B build_sample.py <spk> <out.wav> <out.json> [target_s=25] [max_row_groups=6]
Clip choice: drop clips < 1.8 s or > 9 s, clipped, SNR < 22 dB, or whose median F0 is > 3 semitones off her median
(guards against a second voice under the id). Score = z(F0 range) + z(F0 movement) + z(F0 SD) + 0.6 if the sentence is a
question or exclamation + 0.3 z(HNR). Take the best until >= target s, no repeated sentence.
Processing: 10 ms fades, 0.30 s gaps, resample 44.1 -> 24 kHz (polyphase), gain to -18 LUFS (ITU BS.1770 via ffmpeg
ebur128), look-ahead limiter at -1.5 dBFS (ffmpeg alimiter), 16-bit PCM mono WAV."""
import sys, os, json, re, time, hashlib, subprocess
import numpy as np
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvlib

spk, OUTW, OUTJ = sys.argv[1], sys.argv[2], sys.argv[3]
TARGET = float(sys.argv[4]) if len(sys.argv) > 4 else 25.0
MAXRG = int(sys.argv[5]) if len(sys.argv) > 5 else 6
SR = 24000
idx = json.load(open(cvlib.IDX))
keys = cvlib.row_groups(idx[spk])[:MAXRG]
clips = cvlib.fetch_rows(spk, keys)
for c in clips:
    x, sr = cvlib.decode(c['bytes']); c['x'], c['sr'] = x, sr
    c['f'] = cvlib.feats(x, sr) if 1.8 <= len(x) / sr <= 9.0 else None
ok = [c for c in clips if c['f']]
med = np.median([c['f']['f0_med'] for c in ok])
ok = [c for c in ok if abs(cvlib.st(c['f']['f0_med'], med)) <= 3 and c['f']['clip_frac'] == 0 and c['f'].get('snr_db', 0) >= 22]
z = lambda k: (lambda v: (v - np.nanmean(v)) / (np.nanstd(v) + 1e-9))(np.array([c['f'][k] for c in ok], float))
score = z('f0_range_st') + z('f0_vel') + z('f0_sd_st') + 0.3 * np.nan_to_num(z('hnr'))
for c, s in zip(ok, score):
    c['score'] = float(s) + (0.6 if re.search(r'[?!]', c['transcript'] or '') else 0.0)
ok.sort(key=lambda c: -c['score'])
pick, seen, tot = [], set(), 0.0
for c in ok:
    k = re.sub(r'[^a-z]', '', (c['transcript'] or '').lower())
    if k in seen: continue
    if tot + len(c['x']) / c['sr'] > TARGET + 3: continue
    pick.append(c); seen.add(k); tot += len(c['x']) / c['sr'] + 0.3
    if tot >= TARGET: break
fade = int(0.010 * SR); gap = np.zeros(int(0.30 * SR)); parts, used, t = [], [], 0.0
for c in pick:
    y = c['x'] - c['x'].mean()
    y = resample_poly(y, 80, 147) if c['sr'] == 44100 else resample_poly(y, SR, c['sr'])
    w = np.linspace(0, 1, fade); y[:fade] *= w; y[-fade:] *= w[::-1]
    used.append({'shard': c['shard'], 'row': c['row'], 'sha256_flac': c['sha256'], 'orig_path': c['orig_path'],
                 'transcript': c['transcript'], 'dur_s': round(len(y) / SR, 3), 'starts_at_s': round(t, 3),
                 'score': round(c['score'], 2), 'f0_med': round(c['f']['f0_med'], 1), 'f0_range_st': round(c['f']['f0_range_st'], 2),
                 'labels': {'age': c['age'], 'gender': c['gender'], 'accent': c['accent']}})
    parts += [y, gap]; t += len(y) / SR + 0.3
sig = np.concatenate(parts[:-1]).astype(np.float32)
sig /= max(1e-9, np.abs(sig).max()) / 0.5
raw = sig.tobytes()
m = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                   input=raw, capture_output=True).stderr.decode()
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1])
gain = -18.0 - I
for a in range(30):
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                        f'volume={gain:.2f}dB,alimiter=limit=0.8414:attack=5:release=50:level=disabled', '-ar', str(SR),
                        '-c:a', 'pcm_s16le', OUTW], input=raw, check=True, capture_output=True)
        break
    except subprocess.CalledProcessError:
        time.sleep(20)
m2 = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', OUTW, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode()
I2 = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m2)[-1]); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', m2)
info = {'id': f'globe_{spk}', 'speaker': spk, 'wav': OUTW, 'sha256': hashlib.sha256(open(OUTW, 'rb').read()).hexdigest(),
        'duration_s': round(len(sig) / SR, 2), 'sr': SR, 'lufs': I2, 'true_peak_dbfs': float(pk[-1]) if pk else None,
        'clips_fetched': len(clips), 'clips_eligible': len(ok), 'speaker_f0_median': round(float(med), 1), 'clips_used': used,
        'row_groups_read': [list(k) for k in keys], 'built': time.strftime('%Y-%m-%d')}
for a in range(30):
    try:
        json.dump(info, open(OUTJ, 'w'), indent=1); break
    except OSError:
        time.sleep(20)
print(spk, info['duration_s'], 's', I2, 'LUFS', info['true_peak_dbfs'], 'dBTP', len(used), 'clips', 'of', len(ok))
