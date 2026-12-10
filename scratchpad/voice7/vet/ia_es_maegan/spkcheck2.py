"""Vet check 2: baseline sims to other women from the same show, and 2 s sub-window scan for intruding voices.
Usage: python spkcheck2.py <find_acting_dir>"""
import sys, json, subprocess, numpy as np, sherpa_onnx, parselmouth

F = sys.argv[1]
SR = 16000
SEG = [[213.2, 5.6], [307.7, 7.1], [502.7, 5.6], [513.2, 5.6], [541.7, 7.1], [775.7, 5.6], [903.2, 8.6], [930.2, 5.6],
       [1360.7, 5.6], [1402.7, 5.6], [1705.7, 5.6], [1888.7, 7.1]]
REFS = {
    'caroline_joel': ('112115JoelOhmerMono.mp3', [[58.7, 7.85], [147.2, 5.6], [747.2, 7.1], [948.95, 8.6], [1445.45, 10.1], [1527.2, 5.6]]),
    'ashley': ('AshleyFontenot.mp3', [[339.2, 14], [430.7, 14], [463.7, 14], [648.2, 14], [862.7, 14], [922.7, 14]]),
    'denise': ('RollinWithAlpha.mp3', [[246.2, 7.1], [307.7, 7.1], [337.7, 7.1], [450.2, 11.6], [682.7, 7.1], [753.2, 7.1]]),
}


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def emb(ext, a, s, d):
    st = ext.create_stream(); st.accept_waveform(SR, a[int(s * SR):int((s + d) * SR)]); st.input_finished()
    e = np.array(ext.compute(st)); return e / (np.linalg.norm(e) + 1e-9)


def unit(v): return v / np.linalg.norm(v)


x = load(f'{F}/dl/ia/RunningforCade.mp3')
aud = {k: load(f'{F}/dl/ia/{v[0]}') for k, v in REFS.items()}
out = {}
for name in ('nemo_en_titanet_large', 'wespeaker_en_voxceleb_CAM++'):
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=f'{F}/models/{name}.onnx', num_threads=4))
    E = np.stack([emb(ext, x, s, d) for s, d in SEG]); cen = unit(E.mean(0))
    r = {'sample_self_loo_mean': float(np.mean([unit(np.delete(E, i, 0).mean(0)) @ E[i] for i in range(len(E))]))}
    cents = {}
    for k, (fn, segs) in REFS.items():
        R = np.stack([emb(ext, aud[k], s, d) for s, d in segs]); cents[k] = unit(R.mean(0))
        r[f'sample_vs_{k}'] = round(float(cen @ cents[k]), 3)
    ks = list(cents)
    r['ref_vs_ref'] = {f'{a}~{b}': round(float(cents[a] @ cents[b]), 3) for i, a in enumerate(ks) for b in ks[i + 1:]}
    # 2 s sub-windows, hop 0.5 s, sim to the sample centroid (leave-own-segment-out)
    low = []
    for i, (s, d) in enumerate(SEG):
        c_i = unit(np.delete(E, i, 0).mean(0))
        t = s
        while t + 2.0 <= s + d + 1e-6:
            v = float(emb(ext, x, t, 2.0) @ c_i)
            snd = parselmouth.Sound(x[int(t * SR):int((t + 2) * SR)].astype(np.float64), SR)
            f = snd.to_pitch(pitch_floor=70, pitch_ceiling=600).selected_array['frequency']; f = f[f > 0]
            low.append((round(t, 2), round(v, 3), round(float(np.median(f)) if len(f) else 0, 0)))
            t += 0.5
    sims = [v for _, v, _ in low]
    r['subwin_n'] = len(low); r['subwin_sim_min'] = min(sims); r['subwin_sim_p10'] = float(np.percentile(sims, 10))
    r['subwin_lowest5'] = sorted(low, key=lambda z: z[1])[:5]
    out[name] = r
print(json.dumps(out, indent=1))
