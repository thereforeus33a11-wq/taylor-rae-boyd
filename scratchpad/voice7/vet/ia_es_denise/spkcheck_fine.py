"""Finer check of the 40 s sample: low-pitch runs (male co-host?) and 1 s TitaNet windows vs guest centroid,
Caroline ref and a Kyle ref built from low-pitch windows of the same episode.
Usage: python spkcheck_fine.py <find_acting_dir>"""
import sys, json, subprocess, numpy as np, sherpa_onnx, parselmouth

F = sys.argv[1]
SR = 16000
SEG = [[246.2, 7.1], [307.7, 7.1], [337.7, 7.1], [450.2, 11.6], [682.7, 7.1], [753.2, 7.1], [789.2, 14], [814.7, 7.1],
       [1086.2, 7.1], [1191.2, 8.6], [1354.7, 7.1], [1390.7, 7.1]]
CAR = [[58.7, 7.85], [147.2, 5.6], [747.2, 7.1], [948.95, 8.6], [1445.45, 10.1], [1527.2, 5.6], [1533.2, 7.85],
       [1689.95, 8.6], [1717.7, 7.85], [2070.2, 6.35], [2079.95, 14], [2112.2, 13.85]]


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def unit(v): return v / np.linalg.norm(v)


x = load(f'{F}/dl/ia/RollinWithAlpha.mp3'); xc = load(f'{F}/dl/ia/112115JoelOhmerMono.mp3')
smp = load(f'{F}/samples/ia_es_denise.wav')
out = {}
# 1) low-pitch runs in the sample
p = parselmouth.Sound(smp.astype(np.float64), SR).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=600)
f = p.selected_array['frequency']; ts = p.xs()
runs, cur = [], None
for t, v in zip(ts, f):
    if 0 < v < 150:
        if cur and t - cur[1] <= 0.03: cur[1] = t; cur[2].append(v)
        else:
            if cur: runs.append(cur)
            cur = [t, t, [v]]
    # unvoiced frames do not break a run only if gap <= 0.03 s
if cur: runs.append(cur)
out['sample_lowpitch_runs_ge_0.2s'] = [[round(a, 2), round(b - a + 0.01, 2), round(float(np.median(v)), 0)] for a, b, v in runs if b - a >= 0.19]
out['sample_voiced_frames'] = int((f > 0).sum()); out['sample_frames_under_150'] = int(((f > 0) & (f < 150)).sum())

ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=f'{F}/models/nemo_en_titanet_large.onnx', num_threads=4))


def emb(a, s, d):
    st = ext.create_stream(); st.accept_waveform(SR, a[int(s * SR):int((s + d) * SR)]); st.input_finished()
    return unit(np.array(ext.compute(st)))


cen = unit(np.stack([emb(x, s, d) for s, d in SEG]).mean(0))
car = unit(np.stack([emb(xc, s, d) for s, d in CAR]).mean(0))
# 2) Kyle ref: 3 s windows of the episode with median F0 < 140 Hz and >= 40% voiced, then keep the tight majority
cand = []
pe = parselmouth.Sound(x.astype(np.float64), SR).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=600)
fe = pe.selected_array['frequency']; te = pe.xs()
for s in np.arange(0, len(x) / SR - 3, 1.5):
    m = (te >= s) & (te < s + 3); v = fe[m]; vv = v[v > 0]
    if len(vv) > 0.4 * m.sum() and np.median(vv) < 140: cand.append(float(s))
K = np.stack([emb(x, s, 3.0) for s in cand]) if cand else None
if K is not None and len(K) >= 3:
    kc = unit(K.mean(0)); keep = K @ kc > np.percentile(K @ kc, 30); kc = unit(K[keep].mean(0))
    out['kyle_ref_windows'] = int(keep.sum())
    out['kyle_ref_vs_guest_centroid'] = round(float(kc @ cen), 3); out['kyle_ref_vs_caroline'] = round(float(kc @ car), 3)
else:
    kc = None; out['kyle_ref_windows'] = 0
# 3) 1 s windows of the sample, hop 0.25 s
w = []; t = 0.0
while t + 1.0 <= len(smp) / SR + 1e-6:
    e = emb(smp, t, 1.0)
    w.append((round(t, 2), round(float(e @ cen), 3), round(float(e @ car), 3), round(float(e @ kc), 3) if kc is not None else None))
    t += 0.25
gs = np.array([z[1] for z in w])
out['win1s_n'] = len(w); out['win1s_guest_min'] = float(gs.min()); out['win1s_guest_p10'] = round(float(np.percentile(gs, 10)), 3)
out['win1s_guest_median'] = round(float(np.median(gs)), 3)
out['win1s_other_beats_guest'] = [z for z in w if max(z[2], z[3] if z[3] is not None else -1) > z[1]]
out['win1s_lowest8'] = sorted(w, key=lambda z: z[1])[:8]
print(json.dumps(out, indent=1))
