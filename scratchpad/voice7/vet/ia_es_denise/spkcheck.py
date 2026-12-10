"""Vet check for ia_es_denise: is the sample one speaker (the guest), not the co-host Caroline or Kyle?
Usage: python spkcheck.py <find_acting_dir>"""
import sys, json, subprocess, numpy as np, sherpa_onnx, parselmouth

F = sys.argv[1]
SR = 16000
SEG = [[246.2, 7.1], [307.7, 7.1], [337.7, 7.1], [450.2, 11.6], [682.7, 7.1], [753.2, 7.1], [789.2, 14], [814.7, 7.1],
       [1086.2, 7.1], [1191.2, 8.6], [1354.7, 7.1], [1390.7, 7.1]]
REFS = {
    'caroline_joel': ('112115JoelOhmerMono.mp3', [[58.7, 7.85], [147.2, 5.6], [747.2, 7.1], [948.95, 8.6], [1445.45, 10.1],
                                                  [1527.2, 5.6], [1533.2, 7.85], [1689.95, 8.6], [1717.7, 7.85], [2070.2, 6.35],
                                                  [2079.95, 14], [2112.2, 13.85]]),
    'ashley': ('AshleyFontenot.mp3', [[339.2, 14], [430.7, 14], [463.7, 14], [648.2, 14], [862.7, 14], [922.7, 14]]),
    'maegan': ('RunningforCade.mp3', [[213.2, 5.6], [307.7, 7.1], [502.7, 5.6], [513.2, 5.6], [541.7, 7.1], [775.7, 5.6]]),
}


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def emb_arr(ext, seg):
    st = ext.create_stream(); st.accept_waveform(SR, seg); st.input_finished()
    e = np.array(ext.compute(st)); return e / (np.linalg.norm(e) + 1e-9)


def emb(ext, a, s, d): return emb_arr(ext, a[int(s * SR):int((s + d) * SR)])


def unit(v): return v / np.linalg.norm(v)


def f0med(seg):
    snd = parselmouth.Sound(seg.astype(np.float64), SR)
    f = snd.to_pitch(pitch_floor=70, pitch_ceiling=600).selected_array['frequency']; f = f[f > 0]
    return f


x = load(f'{F}/dl/ia/RollinWithAlpha.mp3')
smp = load(f'{F}/samples/ia_es_denise.wav')
aud = {k: load(f'{F}/dl/ia/{v[0]}') for k, v in REFS.items()}
allf = np.concatenate([f0med(x[int(s * SR):int((s + d) * SR)]) for s, d in SEG])
sf = f0med(smp)
out = {'f0_segments': {'median': round(float(np.median(allf)), 1), 'p5': round(float(np.percentile(allf, 5)), 1),
                       'p95': round(float(np.percentile(allf, 95)), 1), 'share_over_260': round(float((allf > 260).mean()), 3),
                       'share_under_130': round(float((allf < 130).mean()), 3)},
       'f0_sample_wav': {'median': round(float(np.median(sf)), 1), 'p95': round(float(np.percentile(sf, 95)), 1),
                         'share_over_260': round(float((sf > 260).mean()), 3), 'share_under_130': round(float((sf < 130).mean()), 3)},
       'sample_wav_s': round(len(smp) / SR, 2)}
for name in ('nemo_en_titanet_large', 'wespeaker_en_voxceleb_CAM++'):
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=f'{F}/models/{name}.onnx', num_threads=4))
    E = np.stack([emb(ext, x, s, d) for s, d in SEG]); cen = unit(E.mean(0))
    r = {'seg_self_loo': [round(float(unit(np.delete(E, i, 0).mean(0)) @ E[i]), 3) for i in range(len(E))]}
    r['seg_self_loo_mean'] = round(float(np.mean(r['seg_self_loo'])), 3)
    cents = {}
    for k, (fn, segs) in REFS.items():
        R = np.stack([emb(ext, aud[k], s, d) for s, d in segs]); cents[k] = unit(R.mean(0))
        r[f'centroid_vs_{k}'] = round(float(cen @ cents[k]), 3)
    r['per_seg_vs_caroline'] = [round(float(e @ cents['caroline_joel']), 3) for e in E]
    ks = list(cents)
    r['ref_vs_ref'] = {f'{a}~{b}': round(float(cents[a] @ cents[b]), 3) for i, a in enumerate(ks) for b in ks[i + 1:]}
    # 2 s sub-windows of the episode segments, hop 0.5 s, vs leave-own-segment-out centroid and vs Caroline
    low = []
    for i, (s, d) in enumerate(SEG):
        c_i = unit(np.delete(E, i, 0).mean(0)); t = s
        while t + 2.0 <= s + d + 1e-6:
            e = emb(ext, x, t, 2.0); f = f0med(x[int(t * SR):int((t + 2) * SR)])
            low.append((round(t, 2), round(float(e @ c_i), 3), round(float(e @ cents['caroline_joel']), 3),
                        round(float(np.median(f)) if len(f) else 0, 0)))
            t += 0.5
    sims = [z[1] for z in low]
    r['subwin_n'] = len(low); r['subwin_sim_min'] = min(sims); r['subwin_sim_p10'] = round(float(np.percentile(sims, 10)), 3)
    r['subwin_lowest5'] = sorted(low, key=lambda z: z[1])[:5]
    r['subwin_closer_to_caroline'] = [z for z in low if z[2] > z[1]]
    # the published 40 s sample wav itself: 2 s windows vs the 12-segment centroid
    sw = []; t = 0.0
    while t + 2.0 <= len(smp) / SR + 1e-6:
        e = emb_arr(ext, smp[int(t * SR):int((t + 2) * SR)])
        sw.append((round(t, 2), round(float(e @ cen), 3), round(float(e @ cents['caroline_joel']), 3)))
        t += 0.5
    ss = [z[1] for z in sw]
    r['samplewav_vs_centroid_whole'] = round(float(emb_arr(ext, smp) @ cen), 3)
    r['samplewav_vs_caroline_whole'] = round(float(emb_arr(ext, smp) @ cents['caroline_joel']), 3)
    r['samplewav_subwin_min'] = min(ss); r['samplewav_subwin_p10'] = round(float(np.percentile(ss, 10)), 3)
    r['samplewav_lowest5'] = sorted(sw, key=lambda z: z[1])[:5]
    r['samplewav_closer_to_caroline'] = [z for z in sw if z[2] > z[1]]
    out[name] = r
print(json.dumps(out, indent=1))
