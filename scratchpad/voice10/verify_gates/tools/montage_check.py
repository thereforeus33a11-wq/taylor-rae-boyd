"""voice10 VERIFY gates: check ALL_HIS_VOICES.mp3 against the individual pack files and the timestamps file.
For each segment: best offset near the listed start (+-1 s), correlation of the montage segment with the individual file,
and the level difference. Also finds the chime tones (784 / 1175 Hz) before each segment.
Usage: python -I montage_check.py listen_dir out.json"""
import json, sys, subprocess
import numpy as np

D, OUT = sys.argv[1], sys.argv[2]
SR = 22050


def dec(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


M = dec(f'{D}/ALL_HIS_VOICES.mp3')
segs = [('Starting_point_Voice02.mp3', 1.81, 26.76), ('Round9_Taylor_A_female.mp3', 28.57, 111.41), ('Taylor_him_A_did_not_pass.mp3', 113.22, 198.3),
        ('Taylor_him_B_did_not_pass.mp3', 200.07, 281.81), ('Taylor_him_C_did_not_pass.mp3', 283.6, 367.78)]
res = {'montage_s': round(len(M) / SR, 3), 'segments': []}
for fn, st, en in segs:
    x = dec(f'{D}/{fn}')
    probe = x[:SR * 5]
    lo = max(0, int((st - 1.0) * SR)); hi = int((st + 1.0) * SR) + len(probe)
    region = M[lo:hi]
    # normalised cross-correlation via FFT
    n = len(region) + len(probe)
    nfft = 1 << (n - 1).bit_length()
    cc = np.fft.irfft(np.fft.rfft(region, nfft) * np.conj(np.fft.rfft(probe, nfft)), nfft)[:len(region) - len(probe) + 1]
    k = int(np.argmax(cc))
    s0 = lo + k
    seg = M[s0:s0 + len(x)]
    m = min(len(seg), len(x))
    c = float(np.corrcoef(seg[:m], x[:m])[0, 1])
    g = 20 * np.log10(np.sqrt(np.mean(seg[:m] ** 2)) / np.sqrt(np.mean(x[:m] ** 2)))
    # chime: look 1.2 s before the start for 784 and 1175 Hz energy
    ch = M[max(0, s0 - int(1.2 * SR)):s0]
    S = np.abs(np.fft.rfft(ch * np.hanning(len(ch)))); fr = np.fft.rfftfreq(len(ch), 1 / SR)
    def pk(f0): return float(S[(fr > f0 - 15) & (fr < f0 + 15)].max() / (np.median(S) + 1e-12))
    res['segments'].append({'file': fn, 'listed_start_s': st, 'found_start_s': round(s0 / SR, 3), 'listed_end_s': en,
                            'found_end_s': round((s0 + len(x)) / SR, 3), 'corr_with_individual_file': round(c, 5),
                            'level_diff_db': round(float(g), 2), 'chime_784_peak_ratio': round(pk(784), 1), 'chime_1175_peak_ratio': round(pk(1175), 1)})
    print(res['segments'][-1], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
