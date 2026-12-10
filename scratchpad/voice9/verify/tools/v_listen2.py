"""Follow-ups: TitaNet host-scan controls, HF event shape, band energy of the engine-only clone and her refs.
Usage: python -I v_listen2.py"""
import json, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import butter, sosfiltfilt, stft, resample_poly
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'; V=f'{S}/voice9/verify'; SR=16000
def rd(p, want):
    x, sr = sf.read(p, dtype='float64', always_2d=True); x = x.mean(1)
    if sr != want:
        from math import gcd; g = gcd(sr, want); x = resample_poly(x, want // g, sr // g)
    return x
def unit(v): return v/np.linalg.norm(v)
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=f'{S}/voice7/find_acting/models/nemo_en_titanet_large.onnx', num_threads=4))
def emb(y):
    s = ext.create_stream(); s.accept_waveform(SR, y.astype(np.float32)); s.input_finished(); return unit(np.array(ext.compute(s)))
src = rd(f'{V}/src/src_16k.wav', SR)
z = np.load(f'{S}/voice9/work_a/ecapa_win.npz'); c = np.load(f'{S}/voice9/work_refs/fine_centroids.npz')
A, C, K = [unit(c[k]) for k in 'ACK']; E = z['emb']/np.linalg.norm(z['emb'],axis=1,keepdims=True); sa, sc, sk = E@A, E@C, E@K; st = z['start']
music = lambda t: (t < 4) or (194 < t < 203) or (t > 2066)
cent = {}
for L, s0, o1, o2 in (('A', sa, sc, sk), ('C', sc, sa, sk), ('K', sk, sa, sc)):
    idx = [i for i in np.where((s0 > o1 + 0.15) & (s0 > o2 + 0.15) & (s0 > 0.5))[0] if not music(st[i])]
    idx = idx[::max(1, len(idx)//120)][:120]
    cent[L] = unit(np.mean([emb(src[int(st[i]*SR):int((st[i]+1.5)*SR)]) for i in idx], 0))
def scan(x, a, b):
    t = a; r = []
    while t + 1.5 <= b:
        y = x[int(t*SR):int((t+1.5)*SR)]
        if 20*np.log10(np.sqrt(np.mean(y**2))+1e-12) > -45:
            e = emb(y); r.append((e@cent['A'], e@cent['C'], e@cent['K']))
        t += 0.25
    r = np.array(r)
    lab = np.argmax(r, 1)
    return {'n': len(r), 'frac_nearest_A_C_K': [round(float(np.mean(lab == k)), 3) for k in range(3)], 'max_C': round(float(r[:,1].max()), 3), 'max_K': round(float(r[:,2].max()), 3), 'median_A': round(float(np.median(r[:,0])), 3)}
out = {'titanet_controls': {'hosts_intro_20_60s': scan(src, 20, 60), 'hosts_intro_100_150s': scan(src, 100, 150), 'her_clean_369_377': scan(src, 369.0, 376.85), 'her_clean_907_919': scan(src, 907.92, 918.99)}}
ta = rd(f'{V}/work/Taylor_A_16k.wav', SR)
stj = json.load(open(f'{V}/struct.json'))
r = []
for l in stj['lines']:
    s_ = scan(ta, l['start_s'], l['end_s']); r.append({'line': l['line'], **s_})
out['titanet_taylor_per_line'] = r
# HF events shape on 44.1k decode
x, sr = sf.read(f'{V}/work/Taylor_A_44k.wav', dtype='float64')
sos = butter(4, 7000, 'hp', fs=sr, output='sos'); h = sosfiltfilt(sos, x)
ev = []
for t0 in (2.794, 48.979):
    i = int(t0*sr); w = h[i-int(0.03*sr):i+int(0.03*sr)]; e = np.sqrt(np.mean(w**2))
    above = np.abs(w) > 6*e
    idx = np.where(above)[0]
    span_ms = (idx.max()-idx.min())/sr*1000 if len(idx) else 0
    full = x[i-int(0.03*sr):i+int(0.03*sr)]
    ev.append({'t': t0, 'hf_peak_over_rms': round(float(np.abs(w).max()/e), 1), 'samples_over_6x': int(above.sum()), 'span_ms': round(span_ms, 2),
               'hf_peak_dbfs': round(float(20*np.log10(np.abs(w).max())), 1), 'wave_peak_dbfs_60ms': round(float(20*np.log10(np.abs(full).max())), 1)})
out['hf_events'] = ev
def bands(p):
    y = rd(p, 44100); S_ = np.abs(stft(y, 44100, nperseg=4096)[2])**2; ff = np.fft.rfftfreq(4096, 1/44100); tot = S_.sum()
    return {k: round(float(10*np.log10(S_[(ff>=a)&(ff<b)].sum()/tot+1e-20)), 1) for k,(a,b) in {'4k-8k':(4000,8000),'8k-12k':(8000,12000)}.items()}
import glob
out['band_energy'] = {'engine_only_clone_raw_U': bands(f'{S}/voice9/build_light/probe_mont/raw_U.wav'),
                      'd95p10_U': bands(f'{S}/voice9/build_light/probe_mont/d95p10_U.wav'),
                      'd85p10_U': bands(f'{S}/voice9/build_light/probe_mont/d85p10_U.wav'),
                      'her_anchor': bands(f'{S}/voice9/build_light/anchor/her_anchor.wav'),
                      'her_ref_v9r_029': bands(f'{S}/voice9/data/refs/v9r_029.wav') if glob.glob(f'{S}/voice9/data/refs/v9r_029.wav') else None}
json.dump(out, open(f'{V}/listen_proxy2.json','w'), indent=1); print(json.dumps(out))
