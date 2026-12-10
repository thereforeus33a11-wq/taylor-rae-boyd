"""voice12 copy of the round-11 verify acoustics.py (main guarded so measure() can be imported; nothing else changed).
voice10 VERIFY gates: per-line F0 and listen-proxy artifact measures on the decoded pack MP3 lines,
with natural references for scale (her lineup clip, her clean refs, the real partner's sentences, round 9 Taylor A).
Measures per clip:
  f0 mean / median / p10 / p90 (Praat ac, 75-600 Hz, 10 ms, as the judge), range in semitones (p10-p90),
  f0 micro-jitter: median |delta F0| between consecutive voiced 10 ms frames, in cents (warble / roughness proxy),
  f0 4-12 Hz modulation share of voiced-run F0 contour variance (tremolo / warble proxy),
  HNR (Praat cc, voiced frames), jitter local %, shimmer local %, CPPS dB (Praat),
  high-band: voiced-frame energy above 4 kHz rel. 0-4 kHz (dB) and spectral flatness 4-8 kHz (buzz/phasey vs breathy),
  bandwidth: energy above 11.5 kHz rel. total (dB) (24 kHz engines have none),
  pauses: longest internal pause (frames < -45 dB rel. line peak), pause floor dB and pause tonality (music-bed proxy),
  clicks: count of samples whose 2nd difference exceeds 12x the local (10 ms) 2nd-difference RMS and > -40 dBFS,
  end check: RMS of the last 15 ms rel. line RMS (abrupt cut-off proxy).
Usage: python -I acoustics.py out.json label=path [label=path ...]"""
import json, sys, subprocess
import numpy as np
import parselmouth
from parselmouth.praat import call


def load(path, sr=44100):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64), sr


def frames(x, n, h):
    m = 1 + max(0, (len(x) - n) // h)
    idx = np.arange(n)[None, :] + h * np.arange(m)[:, None]
    return x[idx]


def measure(path):
    x, sr = load(path)
    snd = parselmouth.Sound(x, sampling_frequency=sr)
    pt = snd.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = pt.selected_array['frequency']
    v = f > 0
    fv = f[v]
    o = {'dur_s': round(len(x) / sr, 2)}
    if len(fv) < 20:
        o['f0_note'] = 'too little voicing'
        return o
    o['f0_mean_hz'] = round(float(fv.mean()), 1)
    o['f0_median_hz'] = round(float(np.median(fv)), 1)
    o['f0_p10_hz'] = round(float(np.percentile(fv, 10)), 1)
    o['f0_p90_hz'] = round(float(np.percentile(fv, 90)), 1)
    o['f0_range_st_p10_p90'] = round(float(12 * np.log2(np.percentile(fv, 90) / np.percentile(fv, 10))), 2)
    o['voiced_frac'] = round(float(v.mean()), 3)
    # consecutive voiced frame deltas (cents)
    c = 1200 * np.log2(np.where(v, f, np.nan) / 100.0)
    d = np.abs(np.diff(c))
    d = d[np.isfinite(d)]
    o['f0_micro_jitter_cents_median'] = round(float(np.median(d)), 1)
    o['f0_jumps_over_200c_per_s'] = round(float(np.sum(d > 200) / (len(x) / sr)), 2)
    # 4-12 Hz modulation share inside voiced runs of >= 300 ms
    shares = []
    runs, start = [], None
    for i, vv in enumerate(np.append(v, False)):
        if vv and start is None: start = i
        if not vv and start is not None:
            if i - start >= 30: runs.append((start, i))
            start = None
    for a, b in runs:
        seg = c[a:b]; seg = seg - np.polyval(np.polyfit(np.arange(len(seg)), seg, 2), np.arange(len(seg)))
        P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        fr = np.fft.rfftfreq(len(seg), 0.01)
        tot = P[fr >= 1].sum()
        if tot > 0: shares.append(P[(fr >= 4) & (fr <= 12)].sum() / tot)
    o['f0_mod_4_12hz_share'] = round(float(np.median(shares)), 3) if shares else None
    # Praat voice quality
    try:
        hn = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=75)
        hv = hn.values[0]; hv = hv[hv > -100]
        o['hnr_db_mean'] = round(float(np.mean(hv)), 2)
        pp = call(snd, 'To PointProcess (periodic, cc)', 75, 600)
        o['jitter_local_pct'] = round(100 * call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3), 3)
        o['shimmer_local_pct'] = round(100 * call([snd, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6), 3)
        pc = call(snd, 'To PowerCepstrogram', 60, 0.002, 5000, 50)
        o['cpps_db'] = round(call(pc, 'Get CPPS', False, 0.01, 0.001, 60, 330, 0.05, 'Parabolic', 0.001, 0, 'Straight', 'Robust'), 2)
    except Exception as e:
        o['praat_err'] = str(e)[:120]
    # spectral measures, 2048-pt frames, 10 ms hop
    n, h = 2048, 441
    F = frames(x, n, h) * np.hanning(n)
    S = np.abs(np.fft.rfft(F, axis=1)) ** 2
    fr = np.fft.rfftfreq(n, 1 / sr)
    e = 10 * np.log10(S.sum(1) + 1e-20)
    peak = np.percentile(e, 99)
    tidx = (np.arange(len(e)) * h + n // 2) / sr
    vt = np.interp(tidx, pt.xs(), v.astype(float)) > 0.5
    loud = e > peak - 30
    vs = vt & loud
    lo = S[:, (fr > 50) & (fr < 4000)].sum(1); hi = S[:, (fr >= 4000) & (fr < 8000)].sum(1)
    o['hiband_4_8k_rel_0_4k_db_voiced'] = round(float(np.median(10 * np.log10(hi[vs] / lo[vs]))), 1) if vs.sum() else None
    band = S[:, (fr >= 4000) & (fr < 8000)][vs] + 1e-20
    o['flatness_4_8k_voiced'] = round(float(np.median(np.exp(np.mean(np.log(band), 1)) / np.mean(band, 1))), 3) if vs.sum() else None
    tot = S[loud].sum(); top = S[loud][:, fr >= 11500].sum()
    o['energy_above_11k5_rel_db'] = round(float(10 * np.log10(top / tot + 1e-20)), 1)
    # pauses inside the clip (exclude first / last 150 ms)
    inner = (tidx > 0.15) & (tidx < len(x) / sr - 0.15)
    quiet = (e < peak - 45) & inner
    longest, run = 0, 0
    for q in quiet:
        run = run + 1 if q else 0; longest = max(longest, run)
    o['longest_internal_pause_s'] = round(longest * h / sr, 2)
    unv_q = (~vt) & inner & (e < peak - 25)
    if unv_q.sum() >= 10:
        o['pause_floor_db_rel_peak'] = round(float(np.median(e[unv_q]) - peak), 1)
        Q = S[unv_q][:, (fr > 80) & (fr < 4000)] + 1e-20
        o['pause_tonality_peak_to_median_db'] = round(float(np.median(10 * np.log10(Q.max(1) / np.median(Q, 1)))), 1)
    # clicks
    d2 = np.diff(x, 2)
    w = 441
    loc = np.sqrt(np.convolve(d2 ** 2, np.ones(w) / w, mode='same')) + 1e-9
    o['clicks'] = int(np.sum((np.abs(d2) > 12 * loc) & (np.abs(d2) > 10 ** (-40 / 20))))
    # end check
    rms = np.sqrt(np.mean(x ** 2)) + 1e-12
    o['last15ms_rel_rms_db'] = round(float(20 * np.log10(np.sqrt(np.mean(x[-int(0.015 * sr):] ** 2)) / rms + 1e-12)), 1)
    o['first15ms_rel_rms_db'] = round(float(20 * np.log10(np.sqrt(np.mean(x[:int(0.015 * sr)] ** 2)) / rms + 1e-12)), 1)
    return o



if __name__ == '__main__':
    out = {}
    for a in sys.argv[2:]:
        lab, p = a.split('=', 1)
        try:
            out[lab] = measure(p)
        except Exception as e:
            out[lab] = {'error': repr(e)[:200]}
        print(lab, json.dumps(out[lab]), flush=True)
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
