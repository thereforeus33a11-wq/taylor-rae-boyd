import sys, wave, numpy as np, sherpa_onnx, json
wav, model, sample = sys.argv[1], sys.argv[2], sys.argv[3]
def load(p):
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768
    return x, sr
x, sr = load(wav)
cfg = sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=model, num_threads=4)
ex = sherpa_onnx.SpeakerEmbeddingExtractor(cfg)
def emb(seg):
    s = ex.create_stream(); s.accept_waveform(sr, seg); s.input_finished()
    e = np.array(ex.compute(s)); return e/np.linalg.norm(e)
# frame RMS in 30 ms frames
fl = int(0.03*sr); n = len(x)//fl
rms = np.sqrt((x[:n*fl].reshape(n, fl)**2).mean(1)+1e-12); db = 20*np.log10(rms)
win = 3.0; hop = 3.0; E=[]; T=[]; floors=[]
for t0 in np.arange(0, len(x)/sr-win, hop):
    a, b = int(t0*sr), int((t0+win)*sr)
    fr = db[int(t0/0.03):int((t0+win)/0.03)]
    if np.percentile(fr, 70) < -40: continue   # mostly silence
    E.append(emb(x[a:b])); T.append(t0)
E = np.array(E); c = E.mean(0); c /= np.linalg.norm(c)
sims = E @ c
print('windows', len(E), 'cos-to-centroid: min %.3f p5 %.3f median %.3f' % (sims.min(), np.percentile(sims,5), np.median(sims)))
low = [(float(T[i]), round(float(sims[i]),3)) for i in np.argsort(sims)[:12]]
print('lowest windows (t, cos):', low)
# 2-means on embeddings
rng = np.random.default_rng(0); best=None
for _ in range(10):
    C = E[rng.choice(len(E), 2, replace=False)]
    for _ in range(50):
        lab = (E@C.T).argmax(1)
        C = np.array([E[lab==k].mean(0) if (lab==k).any() else C[k] for k in range(2)]); C /= np.linalg.norm(C,axis=1,keepdims=True)
    inter = float(C[0]@C[1]); sizes = np.bincount(lab, minlength=2)
    if best is None or min(sizes)>min(best[1]): best=(inter, sizes, lab)
print('2-means: centroid cos %.3f sizes %s' % (best[0], best[1].tolist()))
if min(best[1])>0:
    k = int(np.argmin(best[1])); print('minor cluster times:', [float(T[i]) for i in np.where(best[2]==k)[0]][:30])
# noise floor per minute: 5th pct frame dB
print('noise floor (p5 dB) by minute:', [round(float(np.percentile(db[int(m*60/0.03):int((m+1)*60/0.03)],5)),1) for m in range(int(len(x)/sr//60)+1)])
print('speech level (p90 dB) by minute:', [round(float(np.percentile(db[int(m*60/0.03):int((m+1)*60/0.03)],90)),1) for m in range(int(len(x)/sr//60)+1)])
# sample vs centroid
s, ssr = load(sample); assert ssr == sr
se=[]
for t0 in np.arange(0, len(s)/sr-win, win): se.append(float(emb(s[int(t0*sr):int((t0+win)*sr)]) @ c))
print('sample windows cos-to-episode-centroid:', [round(v,3) for v in se])
