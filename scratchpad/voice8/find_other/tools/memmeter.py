"""Run the voice8 youth meter on in-memory audio (no temp files). Also: loudness and sample writing helpers.

Usage from another script:
    import memmeter; m = memmeter.Meter(); r = m.score('id', x16k_float)
"""
import hashlib, io, json, os, subprocess, sys
import numpy as np

METER_DIR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/meter'
sys.path.insert(0, METER_DIR)
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
sys.dont_write_bytecode = True
import vfeat  # noqa: E402
import youth_meter as ym  # noqa: E402

SR = 16000
_ARR, _SHA = {}, {}


def _load(path, max_s=None):
    x = np.asarray(_ARR[path], dtype=np.float64)
    if max_s:
        x = x[:int(max_s * SR)]
    x = x - np.mean(x)
    pk = np.max(np.abs(x)) if len(x) else 0
    return x / pk * 0.9 if pk > 0 else x


vfeat.load = _load
ym.sha256 = lambda p: _SHA.get(p, '')


def resample(x, sr_in, sr_out):
    if sr_in == sr_out:
        return np.asarray(x, dtype=np.float64)
    from scipy.signal import resample_poly
    from math import gcd
    g = gcd(int(sr_in), int(sr_out))
    return resample_poly(np.asarray(x, dtype=np.float64), sr_out // g, sr_in // g)


class Meter:
    def __init__(self, dnn=True):
        self.model = None
        if dnn:
            import agemodel
            self.model = agemodel.AgeGender(None)

    def score(self, key, x, sr=SR, sha=''):
        x16 = resample(x, sr, SR)
        _ARR[key] = x16
        _SHA[key] = sha
        try:
            r = ym.measure(key, self.model, 240.0)
        finally:
            _ARR.pop(key, None)
        r['file'] = key
        return r


def compact(r):
    km = r.get('key_measures') or {}
    d = r.get('dnn') or {}
    return {'youth_score': r.get('youth_score'), 'verdict': r.get('verdict'), 'flags': r.get('flags'),
            'exclude_candidate': r.get('exclude_candidate'), 'dnn_age_years': km.get('dnn_age_years'),
            'dnn_p_child': km.get('dnn_p_child'), 'p_female': d.get('dnn_p_female', d.get('p_female')),
            'f0_median': km.get('f0_median'), 'f0_p20': km.get('f0_p20'), 'hnr_db_central': km.get('hnr_db_central'),
            'h1h2_db_central': km.get('h1h2_db_central'), 'snr_db': (r.get('quality') or {}).get('snr_db'),
            'reason': r.get('reason'), 'duration_s': r.get('duration_s'), 'error': r.get('error')}


# ---------------- loudness (ITU-R BS.1770-4 integrated, via ffmpeg ebur128) and writing ----------------

def lufs(x, sr):
    raw = np.clip(np.asarray(x, dtype=np.float32), -1, 1).tobytes()
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', 'pipe:0',
                        '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=raw, capture_output=True)
    txt = p.stderr.decode('utf-8', 'replace')
    i = txt.rfind('Integrated loudness:')
    seg = txt[i:i + 200]
    for line in seg.splitlines():
        line = line.strip()
        if line.startswith('I:'):
            return float(line.split()[1])
    raise RuntimeError('no loudness: ' + txt[-300:])


def _ff(x, sr, af):
    raw = np.asarray(x, dtype=np.float32).tobytes()
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1',
                        '-i', 'pipe:0', '-af', af, '-f', 'f32le', '-ar', str(sr), '-ac', '1', 'pipe:1'],
                       input=raw, capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def normalise(x, sr, target=-18.0, peak_dbfs=-1.0):
    """Gain to the target integrated loudness, with a transparent peak limiter (ffmpeg alimiter, 5 ms attack)
    catching the few plosive / laugh peaks; two passes so the result lands within about 0.3 LU of the target."""
    x = np.asarray(x, dtype=np.float64)
    L0 = lufs(x, sr)
    lim = 10 ** (peak_dbfs / 20)
    g_db = target - L0
    y = x
    limited = False
    for _ in range(3):
        y = x * 10 ** (g_db / 20)
        if np.max(np.abs(y)) > lim:
            y = _ff(y, sr, f'alimiter=limit={lim:.4f}:attack=5:release=60:level=disabled:asc=1')
            y = np.clip(y, -lim, lim)
            limited = True
        L = lufs(y, sr)
        if abs(L - target) < 0.3:
            break
        g_db += target - L
    return y, {'input_lufs': round(L0, 2), 'gain_db': round(g_db, 2), 'output_lufs': round(lufs(y, sr), 2),
               'peak_dbfs': round(20 * np.log10(np.max(np.abs(y)) + 1e-12), 2), 'peak_limiter_used': limited}


def write_wav(path, x, sr):
    import soundfile as sf
    sf.write(path, np.clip(x, -1, 1).astype(np.float32), sr, subtype='PCM_16')
    h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    return h


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def join(segs, sr, gap_s=0.3, fade_s=0.01):
    out = []
    nf = int(fade_s * sr)
    g = np.zeros(int(gap_s * sr))
    for i, s in enumerate(segs):
        s = np.asarray(s, dtype=np.float64).copy()
        if nf and len(s) > 2 * nf:
            ramp = np.linspace(0, 1, nf)
            s[:nf] *= ramp
            s[-nf:] *= ramp[::-1]
        if i:
            out.append(g)
        out.append(s)
    return np.concatenate(out) if out else np.zeros(0)
