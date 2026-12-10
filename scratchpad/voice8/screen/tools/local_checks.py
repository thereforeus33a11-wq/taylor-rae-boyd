"""Local (no-LLM) screening checks for the voice8 candidate samples.
Per file: sha256, duration, loudness (ffmpeg ebur128), SNR estimate, music/tonal-background check in pauses,
second-speaker check (CAM++ embeddings on 2 s windows: cosine of each window to the clip centroid, plus a
2-cluster split), low-F0 (male-range) voicing share, spectral centroid / brightness, F0 stats via parselmouth.
Across files: clip-level CAM++ embedding cosine matrix for duplicate-person detection.
Usage: python -I local_checks.py files.json out.json   (files.json: [{"id","wav",...}])
Measurement only; CAM++ (wespeaker voxceleb, Apache-2.0) via sherpa-onnx."""
import sys, json, subprocess, hashlib, re
import numpy as np
import sherpa_onnx
import parselmouth

MODEL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR = 16000


def load(p, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def loudness(p):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary:'):]
    def g(k):
        m = re.search(k + r':\s+(-?[\d.]+|-inf)', tail)
        return float(m.group(1)) if m and m.group(1) != '-inf' else None
    return {'lufs_i': g('I'), 'lra': g('LRA'), 'true_peak_dbfs': g('Peak')}


def frames_rms(x, n=400, h=160):
    m = 1 + max(0, (len(x) - n) // h)
    idx = np.arange(n)[None, :] + h * np.arange(m)[:, None]
    idx = np.clip(idx, 0, len(x) - 1)
    return np.sqrt(np.mean(x[idx] ** 2, axis=1) + 1e-12), idx


def emb_of(ext, seg):
    s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished()
    e = np.array(ext.compute(s)); return e / (np.linalg.norm(e) + 1e-9)


def analyse(ext, p):
    x = load(p)
    out = {'sha256': sha(p), 'dur_s': round(len(x) / SR, 2)}
    out.update(loudness(p))
    rms, idx = frames_rms(x)
    db = 20 * np.log10(rms + 1e-9)
    hi = np.percentile(db, 95); lo = np.percentile(db, 10)
    out['snr_est_db'] = round(float(hi - lo), 1)
    # pauses: frames >= 30 dB below the loud level
    pause = db < hi - 30
    out['pause_frac'] = round(float(pause.mean()), 3)
    # tonal/music check in pause frames: spectral peakiness (max/median of mean power spectrum, 100-4000 Hz)
    if pause.sum() > 20:
        segs = x[idx[pause]] * np.hanning(400)[None, :]
        P = np.mean(np.abs(np.fft.rfft(segs, n=1024, axis=1)) ** 2, axis=0)
        f = np.fft.rfftfreq(1024, 1 / SR); band = (f > 100) & (f < 4000)
        pb = 10 * np.log10(P[band] + 1e-20)
        out['pause_tonal_peak_db'] = round(float(pb.max() - np.median(pb)), 1)
        out['pause_level_db'] = round(float(np.median(db[pause]) - hi), 1)
    else:
        out['pause_tonal_peak_db'] = None; out['pause_level_db'] = None
    # spectral centroid / brightness on loud frames
    loud = db > hi - 20
    segs = x[idx[loud]] * np.hanning(400)[None, :]
    S = np.abs(np.fft.rfft(segs, n=512, axis=1)) ** 2
    f = np.fft.rfftfreq(512, 1 / SR)
    cen = (S * f[None, :]).sum(1) / (S.sum(1) + 1e-20)
    out['centroid_hz_med'] = round(float(np.median(cen)), 0)
    Pm = S.mean(0)
    e = lambda a, b: Pm[(f >= a) & (f < b)].sum()
    out['hf_ratio_db_2_5k_vs_0_1k'] = round(float(10 * np.log10(e(2000, 5000) / (e(0, 1000) + 1e-20))), 1)
    # F0 via parselmouth (pitch floor 75 to catch male intrusions)
    snd = parselmouth.Sound(x.astype(np.float64), SR)
    pt = snd.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f0 = pt.selected_array['frequency']; f0 = f0[f0 > 0]
    if len(f0) > 20:
        st = 12 * np.log2(f0 / np.median(f0))
        out.update({'f0_med_hz': round(float(np.median(f0)), 1), 'f0_p10_hz': round(float(np.percentile(f0, 10)), 1),
                    'f0_p90_hz': round(float(np.percentile(f0, 90)), 1),
                    'f0_range_st_p5_p95': round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1),
                    'voiced_s': round(len(f0) * 0.01, 1),
                    'low_f0_frac_lt140': round(float(np.mean(f0 < 140)), 3)})
    # speaker consistency: CAM++ on 2 s windows (1 s hop) of loud speech
    n = 2 * SR; h = SR
    starts = list(range(0, max(1, len(x) - n + 1), h))
    wr = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in starts])
    keep = [i for i, r in zip(starts, wr) if 20 * np.log10(r + 1e-9) > 20 * np.log10(wr.max()) - 15]
    E = np.array([emb_of(ext, x[i:i + n]) for i in keep])
    c = E.mean(0); c /= np.linalg.norm(c)
    cs = E @ c
    out['win_n'] = len(keep)
    out['win_cos_to_centroid_min'] = round(float(cs.min()), 3)
    out['win_cos_to_centroid_p10'] = round(float(np.percentile(cs, 10)), 3)
    out['win_cos_to_centroid_med'] = round(float(np.median(cs)), 3)
    out['win_outliers_lt_0p45'] = [round(keep[j] / SR, 1) for j in np.where(cs < 0.45)[0]]
    # 2-cluster split (k-means on cosine) -> cosine between cluster centroids
    if len(E) >= 4:
        a = E[np.argmin(cs)]; b = c
        for _ in range(10):
            lab = (E @ a > E @ b)
            if lab.all() or (~lab).all(): break
            a = E[lab].mean(0); a /= np.linalg.norm(a); b = E[~lab].mean(0); b /= np.linalg.norm(b)
        if not (lab.all() or (~lab).all()):
            out['two_cluster_cos'] = round(float(a @ b), 3)
            out['two_cluster_minor_share'] = round(float(min(lab.mean(), 1 - lab.mean())), 3)
    # whole-clip embedding (mean of window embeddings) for cross-candidate duplicate check
    out['_emb'] = c.tolist()
    return out


if __name__ == '__main__':
    rows = json.load(open(sys.argv[1])); OUT = sys.argv[2]
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=2))
    res = {}
    for r in rows:
        try:
            res[r['id']] = analyse(ext, r['wav'])
        except Exception as e:
            res[r['id']] = {'error': str(e)[:200]}
        print(r['id'], {k: v for k, v in res[r['id']].items() if k != '_emb'}, flush=True)
    ids = [i for i in res if '_emb' in res[i]]
    E = np.array([res[i]['_emb'] for i in ids])
    C = E @ E.T
    pairs = []
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            pairs.append((float(C[a, b]), ids[a], ids[b]))
    pairs.sort(reverse=True)
    for i in ids: res[i].pop('_emb')
    json.dump({'per_file': res, 'cross_cos_top40': [[round(s, 3), a, b] for s, a, b in pairs[:40]],
               'cross_cos_ids': ids, 'cross_cos_matrix': np.round(C, 3).tolist()}, open(OUT, 'w'), indent=1)
    print('top pairs', pairs[:15])
