#!/usr/bin/env python3
"""Youth meter: how old does a voice SOUND, and could it read as a minor? Used on his voice.

The 0-10 youth score was calibrated in the earlier rounds on the user's verdict (round-7 voices A, B, C = "old lady
voices") and on age-labelled adult women (VCTK speakers aged 20-24, GLOBE/Common Voice "twenties" vs
"forties"-"sixties"). The age model's age in years and the possible-minor flag work for any voice.

Usage:
  python youth_meter.py file.wav [file2.flac ...]          one JSON object per file (JSON lines) on stdout
  python youth_meter.py --pretty file.wav                    indented JSON
  python youth_meter.py --no-dnn file.wav                    acoustic features only (no age model, no download)
  python youth_meter.py --age-weights model.safetensors ...  use a local copy of the age-model weights

Run it with a Python that has numpy, scipy and praat-parselmouth, and ffmpeg on PATH, e.g.
  voice7/find_acting/venv/bin/python -I voice8/meter/youth_meter.py file.wav

Output per file: identity (path, sha256, duration), features, component points (0-10 each), youth_score (0-10),
verdict (young / borderline / old), flags (quality problems, possible minor), and a short reason.

Age model: audeering wav2vec2-large-robust-6-ft-age-gender, licence CC BY-NC-SA 4.0, used for measurement only.
Weights stream into RAM; nothing is written to disk.
"""
import argparse, hashlib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import vfeat  # noqa: E402

VERSION = 'youth_meter 1.0 (voice8, 2026-12-08)'

# ---- calibration (set by tools/calibrate.py; see METER.md) ----------------------------------------------------------
# Each component maps one measure to 0-10 points, linearly between an "old" anchor (0) and a "young" anchor (10).
# Fitted by tools/calibrate.py on 117 young / 29 older labelled women + the user's 6 "old" speakers (work/calib_fit.json).
COMPONENTS = {
    # age-model estimate: fixed anchors. The user's "old" voices measure 39-52 years; labelled 20-24s measure ~20-25.
    # Points saturate at 24 years: sounding younger than that earns nothing.
    'dnn_age': {'measure': 'dnn_age_years', 'old': 40.0, 'young': 24.0},
    # clear, non-raspy tone: harmonics-to-noise ratio in the speaker's home pitch register (dB)
    'clear': {'measure': 'hnr_db_central', 'old': 15.7285, 'young': 17.989},
    # light (not pressed) phonation: H1-H2 in the speaker's home register (dB)
    'light': {'measure': 'h1h2_db_central', 'old': -0.0575, 'young': 1.8929},
    # low end of the speaker's pitch range (20th percentile F0, Hz); used only without the age model
    'pitch_floor': {'measure': 'f0_p20', 'old': 157.4007, 'young': 177.4908},
}
WEIGHTS_DNN = {'dnn_age': 0.7555, 'clear': 0.0968, 'light': 0.1477}
WEIGHTS_ACOUSTIC = {'clear': 0.5511, 'light': 0.2686, 'pitch_floor': 0.1804}
THRESH = {'young': 6.5, 'old': 5.0}
# Acoustic measures alone separate young from older women poorly (leave-one-out balanced accuracy 0.65), so without the
# age model the meter can say "old" or "borderline" but never "young".
THRESH_ACOUSTIC = {'young': 99.0, 'old': 5.0}
# ---------------------------------------------------------------------------------------------------------------------


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def quality(x, sr=vfeat.SR):
    """Rough SNR (speech level vs noise floor of 30 ms frames) and clipping share."""
    n = int(0.03 * sr)
    if len(x) < 10 * n:
        return {'snr_db': float('nan'), 'clip_frac': 0.0}
    fr = x[:len(x) // n * n].reshape(-1, n)
    db = 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-12)
    # band limits: energy below 300 Hz (where the speaker's F0 / H1 lives) and above 4 kHz, relative to 300-3000 Hz,
    # over the louder half of 64 ms frames. Phone-band or low-cut audio breaks H1-H2 and makes the age model read young.
    seg = 1024
    fr2 = np.lib.stride_tricks.sliding_window_view(x, seg)[::seg // 2]
    if len(fr2) > 4:
        e = np.mean(fr2 ** 2, axis=1)
        fr2 = fr2[e >= np.median(e)] * np.hanning(seg)
        P = np.mean(np.abs(np.fft.rfft(fr2, axis=1)) ** 2, axis=0)
        f = np.fft.rfftfreq(seg, 1 / sr)
        mid = P[(f >= 300) & (f < 3000)].sum() + 1e-20
        lf = float(10 * np.log10(P[(f >= 80) & (f < 300)].sum() / mid + 1e-12))
        hf = float(10 * np.log10(P[(f >= 4000) & (f < 7500)].sum() / mid + 1e-12))
    else:
        lf = hf = float('nan')
    return {'snr_db': round(float(np.percentile(db, 95) - np.percentile(db, 10)), 1),
            'clip_frac': round(float(np.mean(np.abs(x) > 0.899)), 5),
            'low_band_db': round(lf, 1), 'high_band_db': round(hf, 1)}


def pts(v, old, young):
    if v is None or not np.isfinite(v):
        return None
    t = (v - old) / (young - old)
    return float(np.clip(10.0 * t, 0.0, 10.0))


def score(feat, dnn=None):
    """Return component points, youth score 0-10 and verdict for one file's measures."""
    m = dict(feat)
    if dnn:
        m.update(dnn)
    comp = {}
    for name, c in COMPONENTS.items():
        comp[name] = pts(m.get(c['measure']), c['old'], c['young'])
    use_dnn = dnn is not None and comp.get('dnn_age') is not None
    W = WEIGHTS_DNN if use_dnn else WEIGHTS_ACOUSTIC
    th = THRESH if use_dnn else THRESH_ACOUSTIC
    num = sum(W[k] * comp[k] for k in W if comp.get(k) is not None)
    den = sum(W[k] for k in W if comp.get(k) is not None)
    s = num / den if den > 0 else float('nan')
    verdict = 'young' if s >= th['young'] else ('old' if s < th['old'] else 'borderline')
    return comp, round(float(s), 2), verdict, ('dnn+acoustic' if use_dnn else 'acoustic only'), W


def flags_for(feat, q, dnn):
    fl = []
    if dnn is None:
        fl.append('acoustic only (no age model): low confidence; verdict capped at borderline')
    if feat.get('duration_s', 0) < 10:
        fl.append('short clip (<10 s): score is noisy, use 20 s or more of her speech')
    if feat.get('voiced_s', 0) < 4:
        fl.append('little voiced speech (<4 s)')
    if np.isfinite(q['snr_db']) and q['snr_db'] < 30:
        fl.append(f"noisy recording (SNR about {q['snr_db']:.0f} dB): age estimate and HNR are biased toward old "
                  "(white noise at 30 dB SNR took a young voice from 8.1 to 5.5); denoise or find a cleaner clip")
    if np.isfinite(q.get('low_band_db', np.nan)) and q['low_band_db'] < -16:
        fl.append(f"little energy below 300 Hz ({q['low_band_db']:.0f} dB; normal is -12 to 0): phone-band or low-cut "
                  "audio. H1-H2 is invalid and the age model reads far too young; do not trust this score")
    if np.isfinite(q.get('high_band_db', np.nan)) and q['high_band_db'] < -33:
        fl.append(f"little energy above 4 kHz ({q['high_band_db']:.0f} dB): band-limited audio (low-bitrate or phone); "
                  "score less certain")
    if q['clip_frac'] > 0.001:
        fl.append('clipping')
    if dnn:
        if dnn.get('dnn_p_female', 1) < 0.5:
            fl.append(f"age model hears a male voice (p_female {dnn['dnn_p_female']:.2f}): meter is calibrated on women only")
        if dnn.get('dnn_p_child_max', 0) > 0.30 or dnn.get('dnn_age_years', 99) < 18:
            fl.append('POSSIBLE MINOR: age model hears a child or under-18 voice in part of the clip. Under the brief this '
                      'voice is excluded as a candidate (it also fires on some labelled adults; see METER.md)')
    return fl


def reason(comp, verdict, W):
    names = {'dnn_age': 'age-model estimate', 'clear': 'clear tone (HNR)', 'light': 'light phonation (H1-H2)',
             'pitch_floor': 'low-register pitch (F0 p20)', 'pitch_mid': 'median pitch', 'smooth': 'steady amplitude (shimmer)'}
    have = {k: v for k, v in comp.items() if v is not None and k in W}
    if not have:
        return 'no measures'
    lo = sorted(have, key=have.get)[:2]
    hi = sorted(have, key=have.get, reverse=True)[:2]
    if verdict == 'young':
        return 'young cues: ' + ', '.join(f'{names.get(k, k)} {have[k]:.1f}' for k in hi)
    if verdict == 'old':
        return 'older cues: ' + ', '.join(f'{names.get(k, k)} {have[k]:.1f}' for k in lo)
    return 'mixed: strongest ' + names.get(hi[0], hi[0]) + f' {have[hi[0]]:.1f}, weakest ' + names.get(lo[0], lo[0]) + f' {have[lo[0]]:.1f}'


def measure(path, model=None, max_s=240.0):
    feat = vfeat.features(path, max_s=max_s)
    out = {'file': os.path.abspath(path), 'sha256': sha256(path), 'meter': VERSION}
    if 'error' in feat:
        out.update({'error': feat['error'], 'features': feat, 'youth_score': None, 'verdict': 'unknown'})
        return out
    x = vfeat.load(path, max_s)
    q = quality(x)
    dnn = None
    if model is not None:
        import agemodel
        dnn = agemodel.estimate(model, x[:int(120 * vfeat.SR)])
    comp, s, verdict, basis, W = score(feat, dnn)
    fl = flags_for(feat, q, dnn)
    out.update({
        'duration_s': feat['duration_s'],
        'youth_score': s, 'verdict': verdict, 'basis': basis,
        'points': {k: (round(v, 2) if v is not None else None) for k, v in comp.items()},
        'weights': W,
        'reason': reason(comp, verdict, W),
        'exclude_candidate': any(f.startswith('POSSIBLE MINOR') for f in fl),
        'flags': fl,
        'key_measures': {k: (dnn or {}).get(k, feat.get(k)) for k in
                         ('dnn_age_years', 'dnn_p_child', 'f0_median', 'f0_p20', 'hnr_db_central', 'h1h2_db_central',
                          'shimmer_apq3_central')},
        'quality': q,
        'dnn': dnn,
        'features': feat,
    })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--no-dnn', action='store_true', help='skip the age model (acoustic measures only)')
    ap.add_argument('--age-weights', default=None, help='local model.safetensors for the age model (default: stream from HF)')
    ap.add_argument('--max-s', type=float, default=240.0, help='analyse at most this many seconds per file')
    ap.add_argument('--pretty', action='store_true')
    a = ap.parse_args()
    model = None
    if not a.no_dnn:
        try:
            import agemodel
            model = agemodel.AgeGender(a.age_weights)
        except Exception as e:  # network or memory problem: fall back to the acoustic score
            print(json.dumps({'warning': f'age model unavailable ({str(e)[:120]}); acoustic-only scores'}), file=sys.stderr)
    for p in a.files:
        try:
            r = measure(p, model, a.max_s)
        except Exception as e:
            r = {'file': os.path.abspath(p), 'error': str(e)[:300], 'youth_score': None, 'verdict': 'unknown'}
        print(json.dumps(r, indent=1 if a.pretty else None), flush=True)


if __name__ == '__main__':
    main()
