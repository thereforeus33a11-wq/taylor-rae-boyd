"""Shared helpers for the voice8 Common Voice / GLOBE_V2 finder. CPU only, in-memory (the disk is nearly full).

- HttpFile: seekable read-only file over HTTP range requests (same idea as voice7/find_globe/tools/httpfile.py).
- fetch_rows(): read chosen GLOBE_V2 parquet row groups over HTTP and keep only the wanted speaker's clips, in RAM.
- feats(): per-clip voice measures with praat-parselmouth (F0 level and movement, creak, HNR, jitter, shimmer,
  spectral balance). Used for a quick youth / rasp / liveliness screen and for picking the liveliest clips.
"""
import io, os, json, time, hashlib, collections
import numpy as np
import requests
import soundfile as sf
import parselmouth
from parselmouth.praat import call

BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/main/'
GLOBE_SHA = 'ff1d667d02492b92f6c019c2c35b2db04e61a077'
IDX = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_globe/work/index.json'
S = requests.Session()


class HttpFile(io.RawIOBase):
    def __init__(self, url):
        r = S.head(url, allow_redirects=True, timeout=60); r.raise_for_status()
        self.url = r.url; self.size = int(r.headers['Content-Length']); self.pos = 0; self.nbytes = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        for k in range(5):
            try:
                r = S.get(self.url, headers={'Range': f'bytes={self.pos}-{end}'}, timeout=300); r.raise_for_status()
                b = r.content
                if len(b) != end - self.pos + 1: raise IOError('short read')
                break
            except Exception:
                if k == 4: raise
                time.sleep(3)
        self.nbytes += len(b); self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf)); buf[:len(b)] = b; return len(b)


_pf_cache = {}


def _pf(shard):
    import pyarrow.parquet as pq
    if shard not in _pf_cache:
        f = HttpFile(f'{BASE.replace("/main/", "/" + GLOBE_SHA + "/")}{shard}')
        _pf_cache[shard] = (f, pq.ParquetFile(f))
    return _pf_cache[shard]


def row_groups(idx_entry, max_s=None):
    """(shard, row_group) keys for a speaker, richest first, until max_s seconds are covered."""
    by = collections.defaultdict(float)
    for p, r, d in idx_entry['rows']: by[(p, r // 100)] += d
    keys, tot = [], 0.0
    for k, d in sorted(by.items(), key=lambda x: -x[1]):
        if max_s is not None and tot >= max_s: break
        keys.append(k); tot += d
    return keys


def fetch_rows(spk, keys):
    """Return the speaker's clips in the given row groups: list of dicts with raw FLAC bytes and labels."""
    out = []
    for p, rg in keys:
        for a in range(4):
            try:
                f, pf = _pf(p)
                t = pf.read_row_group(rg, columns=['audio', 'speaker_id', 'transcript', 'duration', 'accent', 'age', 'gender'])
                break
            except Exception:
                _pf_cache.pop(p, None)
                if a == 3: raise
                time.sleep(5)
        sid = t.column('speaker_id').to_pylist()
        for i, s in enumerate(sid):
            if s != spk: continue
            r = t.slice(i, 1).to_pylist()[0]
            b = r['audio']['bytes']
            out.append({'spk': s, 'shard': p, 'row': rg * 100 + i, 'bytes': b, 'sha256': hashlib.sha256(b).hexdigest(),
                        'orig_path': r['audio']['path'], 'transcript': r['transcript'], 'duration': r['duration'],
                        'accent': r['accent'], 'age': r['age'], 'gender': r['gender']})
    return out


def decode(b):
    x, sr = sf.read(io.BytesIO(b), dtype='float64', always_2d=True)
    return x.mean(1), sr


def st(f, ref=100.0):
    return 12.0 * np.log2(np.asarray(f, dtype=float) / ref)


def feats(x, sr, floor=100.0, ceil=500.0):
    """Per-clip measures. Returns None if too little voicing."""
    x = x - x.mean()
    pk = np.abs(x).max()
    if pk <= 0: return None
    clip_frac = float(np.mean(np.abs(x) > 0.995))
    snd = parselmouth.Sound(x / pk * 0.9, sr)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=floor, max_number_of_candidates=15, very_accurate=False,
                        silence_threshold=0.03, voicing_threshold=0.45, octave_cost=0.01, octave_jump_cost=0.35,
                        voiced_unvoiced_cost=0.14, pitch_ceiling=ceil)
    f0 = p.selected_array['frequency']; v = f0 > 0
    if v.sum() < 30: return None
    fv = f0[v]; s = st(fv)
    med = float(np.median(fv))
    o = {'dur': len(x) / sr, 'voiced_s': float(v.sum() * 0.01), 'f0_med': med, 'f0_mean': float(fv.mean()),
         'f0_p05': float(np.percentile(fv, 5)), 'f0_p95': float(np.percentile(fv, 95)),
         'f0_range_st': float(np.percentile(s, 95) - np.percentile(s, 5)), 'f0_sd_st': float(s.std()),
         'clip_frac': clip_frac}
    # creak-ish share: voiced frames far below the clip median
    o['low_frac'] = float(np.mean(fv < med * 0.7))
    # F0 movement speed (st per second) between adjacent voiced frames: livelier speech moves more
    dv = np.abs(np.diff(s))[np.diff(np.flatnonzero(v)) == 1]
    o['f0_vel'] = float(np.median(dv) / 0.01) if len(dv) else np.nan
    try:
        h = snd.to_harmonicity_cc(0.01, floor, 0.1, 1.0)
        hv = h.values[0]; hv = hv[hv > -100]
        o['hnr'] = float(np.median(hv)) if len(hv) else np.nan
    except Exception:
        o['hnr'] = np.nan
    try:
        pp = call(snd, 'To PointProcess (periodic, cc)', floor, ceil)
        o['jitter'] = float(call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3))
        o['shimmer'] = float(call([snd, pp], 'Get shimmer (apq3)', 0, 0, 0.0001, 0.02, 1.3, 1.6))
    except Exception:
        o['jitter'] = o['shimmer'] = np.nan
    # spectral balance on voiced frames (25 ms frames at the pitch-track times)
    n = int(0.025 * sr); win = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / sr)
    t = p.xs()[v]; P = np.zeros(len(fr)); k = 0
    for tt in t[::2]:
        a = int(tt * sr - n / 2)
        if a < 0 or a + n > len(x): continue
        P += np.abs(np.fft.rfft(x[a:a + n] * win)) ** 2; k += 1
    if k:
        P /= k
        band = lambda lo, hi: P[(fr >= lo) & (fr < hi)].sum() + 1e-20
        o['alpha_db'] = float(10 * np.log10(band(1000, 5000) / band(50, 1000)))
        o['hamm_db'] = float(10 * np.log10(P[(fr >= 0) & (fr < 2000)].max() / P[(fr >= 2000) & (fr < 5000)].max()))
        m = (fr >= 50) & (fr <= min(8000, sr / 2))
        o['centroid'] = float((fr[m] * P[m]).sum() / P[m].sum())
        hi = (fr >= 6000) & (fr <= min(11000, sr / 2 - 200))
        o['hf_db'] = float(10 * np.log10(P[hi].sum() / P[m].sum())) if hi.any() else np.nan
    # crude SNR: speech-frame energy vs quietest 10 % of 20 ms frames
    fl = int(0.02 * sr); nfr = len(x) // fl
    if nfr > 10:
        e = (x[:nfr * fl].reshape(nfr, fl) ** 2).mean(1) + 1e-12
        o['snr_db'] = float(10 * np.log10(np.percentile(e, 90) / np.percentile(e, 10)))
    return o


AGG = ['f0_med', 'f0_p05', 'f0_p95', 'f0_range_st', 'f0_sd_st', 'f0_vel', 'low_frac', 'hnr', 'jitter', 'shimmer',
       'alpha_db', 'hamm_db', 'centroid', 'hf_db', 'snr_db', 'clip_frac']


def aggregate(rows):
    """Median over clips, plus one-speaker check on clip-median F0."""
    o = {'n_clips': len(rows), 'secs': float(sum(r['dur'] for r in rows))}
    for k in AGG:
        v = [r[k] for r in rows if isinstance(r.get(k), float) and np.isfinite(r[k])]
        o[k] = float(np.median(v)) if v else np.nan
    cm = st([r['f0_med'] for r in rows])
    o['clipf0_iqr_st'] = float(np.subtract(*np.percentile(cm, [75, 25])))
    o['share_off_4st'] = float(np.mean(np.abs(cm - np.median(cm)) > 4))
    return o
