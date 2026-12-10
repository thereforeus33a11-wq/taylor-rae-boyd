"""Vet check: are the 12 sample segments one speaker? Compare to the co-host Caroline reference.
Usage: python spkcheck.py <episode.mp3> <caroline_ep.mp3> <model_dir>"""
import sys, json, subprocess, numpy as np, sherpa_onnx, parselmouth

ep, car_ep, mdir = sys.argv[1:4]
SR = 16000
SEG = [[213.2, 5.6], [307.7, 7.1], [502.7, 5.6], [513.2, 5.6], [541.7, 7.1], [775.7, 5.6], [903.2, 8.6], [930.2, 5.6],
       [1360.7, 5.6], [1402.7, 5.6], [1705.7, 5.6], [1888.7, 7.1]]
CAR = [[58.7, 7.85], [147.2, 5.6], [747.2, 7.1], [948.95, 8.6], [1445.45, 10.1], [1527.2, 5.6], [1533.2, 7.85],
       [1689.95, 8.6], [1717.7, 7.85], [2070.2, 6.35], [2079.95, 14], [2112.2, 13.85]]


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


x, xc = load(ep), load(car_ep)
models = {'titanet': f'{mdir}/nemo_en_titanet_large.onnx', 'campp': f'{mdir}/wespeaker_en_voxceleb_CAM++.onnx'}


def emb(ext, a, s, d):
    seg = a[int(s * SR):int((s + d) * SR)]
    st = ext.create_stream(); st.accept_waveform(SR, seg); st.input_finished()
    e = np.array(ext.compute(st)); return e / (np.linalg.norm(e) + 1e-9)


def f0(a, s, d):
    snd = parselmouth.Sound(a[int(s * SR):int((s + d) * SR)].astype(np.float64), SR)
    v = snd.to_pitch(pitch_floor=70, pitch_ceiling=600).selected_array['frequency']
    v = v[v > 0]
    return (float(np.median(v)), float(np.percentile(v, 90))) if len(v) else (0.0, 0.0)


res = {'f0': [f0(x, s, d) for s, d in SEG], 'f0_caroline': [f0(xc, s, d) for s, d in CAR]}
for name, m in models.items():
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=m, num_threads=4))
    E = np.stack([emb(ext, x, s, d) for s, d in SEG])
    C = np.stack([emb(ext, xc, s, d) for s, d in CAR])
    cref = C.mean(0); cref /= np.linalg.norm(cref)
    S = E @ E.T
    loo = []
    for i in range(len(E)):
        o = np.delete(E, i, 0).mean(0); o /= np.linalg.norm(o); loo.append(float(E[i] @ o))
    cc = C @ C.T
    res[name] = {'pairwise_min': float(S[np.triu_indices(len(E), 1)].min()),
                 'pairwise_mean': float(S[np.triu_indices(len(E), 1)].mean()),
                 'leave_one_out_sim': [round(v, 3) for v in loo],
                 'sim_to_caroline_ref': [round(float(e @ cref), 3) for e in E],
                 'caroline_self_pairwise_mean': float(cc[np.triu_indices(len(C), 1)].mean()),
                 'sample_centroid_vs_caroline': float((E.mean(0) / np.linalg.norm(E.mean(0))) @ cref)}
print(json.dumps(res, indent=1))
