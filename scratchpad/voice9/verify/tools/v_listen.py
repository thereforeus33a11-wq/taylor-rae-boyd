"""Listen-proxy checks on the pack pick (Taylor_A, MP3 decode), with controls from the source episode.
1. Host-voice check: CAM++ (wespeaker, sherpa-onnx, CPU) 1.5 s windows; host centroids built from source windows that the
   data stage's ECAPA fine centroids label as K (male host) or C (female co-host); guest A likewise.
2. Low-F0 runs (male-host proxy): voiced F0 < 145 Hz for >= 0.15 s.
3. Music proxy: stable spectral peaks (same bin +-1) held >= 0.8 s; controls = source music (intro/outro) and her clean speech.
4. Artifacts: clipping, clicks (HF impulses), sudden broadband jumps, line-edge levels, longest internal pause, band energy.
5. Third-model distinctness sanity (CAM++ and TitaNet): centroid cosines Taylor vs her, vs engine-only clone, vs 3 local strangers.
Usage: python -I v_listen.py
"""
import json, numpy as np, soundfile as sf, parselmouth, sherpa_onnx
from scipy.signal import butter, sosfiltfilt, stft, resample_poly

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice9/verify'
SR = 16000
out = {}


def rd(p, sr_want=SR):
    x, sr = sf.read(p, dtype='float64', always_2d=True); x = x.mean(1)
    if sr != sr_want:
        from math import gcd
        g = gcd(sr, sr_want); x = resample_poly(x, sr_want // g, sr // g)
    return x


src = rd(f'{V}/src/src_16k.wav')
ta = rd(f'{V}/work/Taylor_A_16k.wav')
st = json.load(open(f'{V}/struct.json'))
LINES = [(l['start_s'], l['end_s']) for l in st['lines']]

exts = {
    'campp': sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(
        model=f'{S}/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx', num_threads=4)),
    'titanet': sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(
        model=f'{S}/voice7/find_acting/models/nemo_en_titanet_large.onnx', num_threads=4)),
}


def emb(y, m='campp'):
    e = exts[m]; s = e.create_stream(); s.accept_waveform(SR, y.astype(np.float32)); s.input_finished()
    v = np.array(e.compute(s)); return v / np.linalg.norm(v)


def unit(v): return v / np.linalg.norm(v)


# ---------- 1. host voice ----------
z = np.load(f'{S}/voice9/work_a/ecapa_win.npz'); c = np.load(f'{S}/voice9/work_refs/fine_centroids.npz')
A, C, K = [unit(c[k]) for k in 'ACK']
E = z['emb'] / np.linalg.norm(z['emb'], axis=1, keepdims=True)
sa, sc, sk = E @ A, E @ C, E @ K
starts = z['start']
music = lambda t: (t < 4) or (194 < t < 203) or (t > 2066)
lab = {}
for L, s0, o1, o2 in (('A', sa, sc, sk), ('C', sc, sa, sk), ('K', sk, sa, sc)):
    idx = [i for i in np.where((s0 > o1 + 0.15) & (s0 > o2 + 0.15) & (s0 > 0.5))[0] if not music(starts[i])]
    idx = idx[::max(1, len(idx) // 120)][:120]
    lab[L] = idx
cent = {}
for m in exts:
    cent[m] = {L: unit(np.mean([emb(src[int(starts[i] * SR):int((starts[i] + 1.5) * SR)], m) for i in idx], 0)) for L, idx in lab.items()}
out['host_centroids'] = {m: {'A.C': round(float(cent[m]['A'] @ cent[m]['C']), 3), 'A.K': round(float(cent[m]['A'] @ cent[m]['K']), 3),
                             'C.K': round(float(cent[m]['C'] @ cent[m]['K']), 3), 'n_windows': {L: len(i) for L, i in lab.items()}} for m in exts}


def windows(x, spans, win=1.5, hop=0.25, floor_db=-45):
    W = []
    for a, b in spans:
        t = a
        while t + win <= b + 1e-9:
            y = x[int(t * SR):int((t + win) * SR)]
            if 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12) > floor_db: W.append((round(t, 2), y))
            t += hop
    return W


def host_scan(x, spans, m='campp'):
    W = windows(x, spans)
    embs = np.stack([emb(y, m) for _, y in W])
    own = unit(embs.mean(0))
    so, sA, sC, sK = embs @ own, embs @ cent[m]['A'], embs @ cent[m]['C'], embs @ cent[m]['K']
    worst = int(np.argmin(so - np.maximum(sC, sK)))
    return {'n_windows': len(W), 'own_centroid_cos_min': round(float(so.min()), 3), 'own_centroid_cos_p05': round(float(np.percentile(so, 5)), 3),
            'own_centroid_cos_median': round(float(np.median(so)), 3),
            'cohost_C_cos_max': round(float(sC.max()), 3), 'host_K_cos_max': round(float(sK.max()), 3),
            'guest_A_cos_median': round(float(np.median(sA)), 3),
            'windows_closer_to_a_host_than_to_own': int(np.sum(np.maximum(sC, sK) >= so)),
            'windows_host_cos_over_0.5': int(np.sum(np.maximum(sC, sK) > 0.5)),
            'worst_window_t': W[worst][0], 'worst_margin_own_minus_host': round(float((so - np.maximum(sC, sK))[worst]), 3)}


out['host_scan'] = {
    'taylor_a': {m: host_scan(ta, LINES, m) for m in exts},
    'control_hosts_intro_20_60s': host_scan(src, [(20, 60)]),
    'control_her_clean_369_377': host_scan(src, [(369.0, 376.85)]),
}
# per-line min own-centroid cos (CAM++)
W = windows(ta, LINES); embs = np.stack([emb(y) for _, y in W]); own = unit(embs.mean(0))
per = []
for n, (a, b) in enumerate(LINES, 1):
    ii = [k for k, (t, _) in enumerate(W) if a <= t < b]
    so = embs[ii] @ own; sh = np.maximum(embs[ii] @ cent['campp']['C'], embs[ii] @ cent['campp']['K'])
    per.append({'line': n, 'own_min': round(float(so.min()), 3), 'own_med': round(float(np.median(so)), 3), 'host_max': round(float(sh.max()), 3)})
out['host_scan']['taylor_a_per_line_campp'] = per

# ---------- 2. low-F0 runs ----------
def lowf0(x, spans):
    snd = parselmouth.Sound(x, SR); p = snd.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = p.selected_array['frequency']; t = p.xs()
    res = []
    for a, b in spans:
        m = (t >= a) & (t < b); ff = f[m]; tt = t[m]
        low = (ff > 0) & (ff < 145)
        i = 0
        while i < len(low):
            if low[i]:
                j = i
                while j < len(low) and low[j]: j += 1
                if (j - i) * 0.01 >= 0.15: res.append([round(float(tt[i]), 2), round((j - i) * 0.01, 2), round(float(np.median(ff[i:j])), 1)])
                i = j
            else: i += 1
    v = f[f > 0]
    return {'runs_lt145Hz_ge0.15s': res, 'voiced_frac_lt145Hz': round(float(np.mean(v < 145)), 4)}


out['low_f0'] = {'taylor_a': lowf0(ta, LINES), 'control_hosts_intro_20_60s': lowf0(src, [(20, 60)])}

# ---------- 3. music proxy ----------
def tonal(x, spans, hold=0.8):
    f, t, Z = stft(x, SR, nperseg=2048, noverlap=2048 - 160)
    P = 20 * np.log10(np.abs(Z) + 1e-10)
    band = (f > 150) & (f < 4000)
    res = []
    for a, b in spans:
        m = (t >= a) & (t < b); Pm = P[:, m]
        if Pm.shape[1] < 10: continue
        # peaks: local max over +-2 bins and > 15 dB above frame median within band
        med = np.median(Pm[band], 0)
        pk = np.zeros_like(Pm, bool)
        for k in np.where(band)[0]:
            pk[k] = (Pm[k] >= Pm[k - 2:k + 3].max(0)) & (Pm[k] > med + 15)
        pk = pk | np.roll(pk, 1, 0) | np.roll(pk, -1, 0)
        need = int(hold / (160 / SR))
        best = 0; where = None
        for k in np.where(band)[0]:
            r = pk[k].astype(int); run = 0
            for j, v in enumerate(r):
                run = run + 1 if v else 0
                if run > best: best = run; where = (round(float(f[k]), 1), round(float(t[m][j] - run * 0.01), 2))
        res.append({'span': [a, b], 'longest_steady_peak_s': round(best * 160 / SR, 2), 'at_hz_t': where, 'flag': best >= need})
    return res


out['music_proxy'] = {
    'taylor_a_lines': tonal(ta, LINES),
    'control_source_music_intro_0_4s': tonal(src, [(0, 4)]),
    'control_source_music_194_203s': tonal(src, [(194, 203)]),
    'control_source_outro_2070_2100s': tonal(src, [(2070, 2100)]),
    'control_her_speech_369_377s': tonal(src, [(369.0, 376.85)]),
}

# ---------- 4. artifacts (44.1 kHz decode) ----------
x44, _ = sf.read(f'{V}/work/Taylor_A_44k.wav', dtype='float64')
sp44, _ = sf.read(f'{V}/work/Starting_point_Voice02_44k.wav', dtype='float64')


def artifacts(x, sr=44100):
    o = {'clip_samples_ge_0.99': int(np.sum(np.abs(x) >= 0.99)), 'peak_dbfs': round(float(20 * np.log10(np.abs(x).max())), 2),
         'dc_offset': round(float(x.mean()), 6)}
    sos = butter(4, 7000, 'hp', fs=sr, output='sos'); h = sosfiltfilt(sos, x)
    n = int(0.02 * sr); e = np.sqrt(np.convolve(h ** 2, np.ones(n) / n, 'same')) + 1e-9
    spk = (np.abs(h) > 12 * e) & (np.abs(h) > 10 ** (-40 / 20))
    idx = np.where(spk)[0]
    ev = []
    for i in idx:
        if not ev or i - ev[-1] > int(0.01 * sr): ev.append(i)
    o['hf_click_events'] = len(ev); o['hf_click_events_per_min'] = round(len(ev) / (len(x) / sr / 60), 2)
    o['hf_click_times_s'] = [round(i / sr, 3) for i in ev[:20]]
    # sudden broadband jumps (10 ms frames, > 30 dB rise into a loud frame)
    hop = int(0.01 * sr); fr = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9 for i in range(0, len(x) - hop, hop)])
    d = 20 * np.log10(fr[1:] / fr[:-1]); loud = 20 * np.log10(fr[1:]) > -30
    o['jumps_gt30dB_into_loud_frame'] = [round((k + 1) * 0.01, 2) for k in np.where((d > 30) & loud)[0]][:20]
    f, P = np.fft.rfftfreq(8192, 1 / sr), None
    S_ = np.abs(stft(x, sr, nperseg=4096)[2]) ** 2; ff = np.fft.rfftfreq(4096, 1 / sr)
    tot = S_.sum()
    o['band_energy_db'] = {k: round(float(10 * np.log10(S_[(ff >= a) & (ff < b)].sum() / tot + 1e-20)), 1)
                           for k, (a, b) in {'<300': (0, 300), '300-4k': (300, 4000), '4k-8k': (4000, 8000), '8k-12k': (8000, 12000), '>12k': (12000, 22050)}.items()}
    return o


out['artifacts'] = {'taylor_a': artifacts(x44), 'starting_point_ref': artifacts(sp44)}
edges = []
for n in range(1, 11):
    y, sr = sf.read(f'{S}/voice9/build_light/light_d85_U/l{n:02d}.wav', dtype='float64')
    if y.ndim > 1: y = y.mean(1)
    k = int(0.01 * sr); act = np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) if np.any(np.abs(y) > 0.01) else 1e-9
    db = lambda s: round(float(20 * np.log10((np.sqrt(np.mean(s ** 2)) + 1e-12) / act)), 1)
    hop = int(0.01 * sr); fr = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    q = 20 * np.log10(fr / act + 1e-12) < -35
    longest = 0; run = 0; inside = False; first = np.argmax(~q); last = len(q) - np.argmax(~q[::-1])
    for v in q[first:last]:
        run = run + 1 if v else 0; longest = max(longest, run)
    edges.append({'line': n, 'first10ms_db_rel': db(y[:k]), 'last10ms_db_rel': db(y[-k:]), 'lead_silence_s': round(first * 0.01, 2),
                  'tail_silence_s': round((len(q) - last) * 0.01, 2), 'longest_internal_pause_s': round(longest * 0.01, 2)})
out['line_edges'] = edges

# ---------- 5. third-model distinctness sanity ----------
import glob
man = [json.loads(l) for l in open(f'{S}/voice9/data/dataset_manifest.jsonl')]
her = [src[int(d['source_start_s'] * SR):int(d['source_end_s'] * SR)] for d in man]
tay = [ta[int(a * SR):int(b * SR)] for a, b in LINES]
rawU = rd(f'{S}/voice9/build_light/probe_mont/raw_U.wav')
# split engine-only clone montage into ~8 s chunks
raw_chunks = [rawU[i:i + 8 * SR] for i in range(0, len(rawU) - 4 * SR, 8 * SR)]
strangers = {}
for sid in ('S_002191', 'S_007685', 'S_004576'):
    fs = sorted(glob.glob(f'{S}/voice7/find_globe/dl/{sid}/*.wav')) + sorted(glob.glob(f'{S}/voice7/find_globe/dl/{sid}/*.flac')) + sorted(glob.glob(f'{S}/voice7/find_globe/dl/{sid}/*.mp3'))
    if fs: strangers[sid] = [rd(p) for p in fs[:40]]
sanity = {}
rng = np.random.default_rng(5)
for m in exts:
    Eh = np.stack([emb(y, m) for y in her]); Et = np.stack([emb(y, m) for y in tay]); Er = np.stack([emb(y, m) for y in raw_chunks])
    Es = {k: np.stack([emb(y, m) for y in v]) for k, v in strangers.items()}
    def k10(X, Y, R=200):
        return float(np.mean([unit(X[rng.choice(len(X), min(10, len(X)), replace=False)].mean(0)) @ unit(Y[rng.choice(len(Y), min(10, len(Y)), replace=False)].mean(0)) for _ in range(R)]))
    half = float(np.mean([(lambda p: unit(Eh[p[:10]].mean(0)) @ unit(Eh[p[10:20]].mean(0)))(rng.permutation(len(Eh))) for _ in range(200)]))
    sanity[m] = {'her_vs_her_halfsplit_k10': round(half, 3), 'taylor_a_vs_her_k10': round(k10(Et, Eh), 3),
                 'engine_only_clone_vs_her_k10': round(k10(Er, Eh), 3),
                 'taylor_a_vs_strangers_k10': {k: round(k10(Et, v), 3) for k, v in Es.items()},
                 'her_vs_strangers_k10': {k: round(k10(Eh, v), 3) for k, v in Es.items()},
                 'n': {'her': len(Eh), 'taylor_lines': len(Et), 'clone_chunks': len(Er), **{k: len(v) for k, v in Es.items()}}}
out['third_model_sanity'] = sanity
json.dump(out, open(f'{V}/listen_proxy.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
