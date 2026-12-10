"""Compare VCTK mic1 (DPA 4035) and mic2 (MKH 800) for one speaker: low-frequency share, noise floor, SNR, HF share."""
import glob, json, sys
import numpy as np, soundfile as sf
spk, VD = sys.argv[1], sys.argv[2]
out = {}
for mic in ('mic1', 'mic2'):
    fs = sorted(glob.glob(f'{VD}/wav48_silence_trimmed/{spk}/{spk}_*_{mic}.flac'))
    fs = [f for f in fs if int(f.split('_')[-2]) >= 25][:60]
    lf, hf, nf, sp, peaks = [], [], [], [], []
    for f in fs:
        x, sr = sf.read(f); x = x - x.mean()
        X = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / sr)
        lf.append(X[fr < 80].sum() / X.sum()); hf.append(X[fr > 8000].sum() / X.sum())
        n = int(0.02 * sr); fr_rms = np.sqrt(np.array([np.mean(x[i:i + n] ** 2) for i in range(0, len(x) - n, n)]) + 1e-12)
        nf.append(20 * np.log10(np.percentile(fr_rms, 10))); sp.append(20 * np.log10(np.percentile(fr_rms, 95)))
        peaks.append(np.abs(x).max())
    out[mic] = {'n': len(fs), 'lf_below_80hz_share_median': round(float(np.median(lf)), 4), 'hf_above_8k_share_median': round(float(np.median(hf)), 5),
                'noise_floor_p10_dbfs': round(float(np.median(nf)), 1), 'speech_p95_dbfs': round(float(np.median(sp)), 1),
                'snr_db': round(float(np.median(np.array(sp) - np.array(nf))), 1), 'max_peak': round(float(max(peaks)), 3)}
print(json.dumps(out, indent=1))
