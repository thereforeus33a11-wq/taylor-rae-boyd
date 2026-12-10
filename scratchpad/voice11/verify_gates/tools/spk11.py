"""voice11 VERIFY: one-speaker and distinctness cross-check on the packed MP3 lines with two independent local
speaker models (sherpa-onnx: CAM++ and TitaNet; NOT the judge's ECAPA/WavLM, so no fixed bounds, only scale).
- per pick: 10-line centroid; leave-one-out cosine of each line; 2 s windows (1 s hop) vs the pick centroid
  (a second voice, e.g. a podcast host, shows as a low window)
- her: 20 clean refs (round 9) centroid; LOO baseline; Starting_point 2 s windows (host check on her own clip)
- cross: pick vs her, pick vs partner 1 / partner 2 (3 local clips each), her half-split (same-person scale)
Usage: python -I spk11.py work_dir her_refs_dir p345_dir p301_dir starting_point.mp3 out.json -- model.onnx ..."""
import sys, os, json, subprocess, glob
import numpy as np, sherpa_onnx

a = sys.argv[1:]
k = a.index('--')
W, HER, P1, P2, SP, OUT = a[:6]
MODELS = a[k + 1:]
SR = 16000


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def windows(x, win=2.0, hop=1.0):
    n, h = int(win * SR), int(hop * SR)
    out = []
    for s in range(0, max(1, len(x) - n + 1), h):
        seg = x[s:s + n]
        if 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12) > -45:
            out.append((round(s / SR, 1), seg))
    return out


lines = {L: [load(f'{W}/{L}_l{i:02d}_16k.wav') for i in range(1, 11)] for L in 'ABC'}
her = [load(p) for p in sorted(glob.glob(f'{HER}/*.wav'))]
p1 = [load(p) for p in sorted(glob.glob(f'{P1}/*.wav'))]
p2 = [load(p) for p in sorted(glob.glob(f'{P2}/*.wav'))]
sp = load(SP)
res = {'n_her_refs': len(her), 'n_p345': len(p1), 'n_p301': len(p2), 'models': {}}


def unit(v): return v / (np.linalg.norm(v) + 1e-9)


for m in MODELS:
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=m, num_threads=4))

    def emb(x):
        s = ext.create_stream(); s.accept_waveform(SR, x); s.input_finished()
        return unit(np.array(ext.compute(s)))

    def loo(E):
        t = E.sum(0)
        return [float(E[i] @ unit(t - E[i])) for i in range(len(E))]

    Eher = np.stack([emb(x) for x in her]); cher = unit(Eher.sum(0))
    Ep1 = np.stack([emb(x) for x in p1]); cp1 = unit(Ep1.sum(0))
    Ep2 = np.stack([emb(x) for x in p2]); cp2 = unit(Ep2.sum(0))
    spw = windows(sp)
    Esp = np.stack([emb(s) for _, s in spw]); csp = unit(Esp.sum(0))
    o = {'her_refs_loo_median': round(float(np.median(loo(Eher))), 3), 'her_refs_loo_min': round(float(np.min(loo(Eher))), 3),
         'her_half_split': round(float(unit(Eher[0::2].sum(0)) @ unit(Eher[1::2].sum(0))), 3),
         'her_refs_vs_starting_point': round(float(cher @ csp), 3),
         'starting_point_windows_vs_own_centroid_min': round(float(np.min(Esp @ csp)), 3),
         'starting_point_windows_vs_her_refs_min': round(float(np.min(Esp @ cher)), 3),
         'starting_point_windows_vs_her_refs': [[t, round(float(e @ cher), 3)] for (t, _), e in zip(spw, Esp)],
         'p345_vs_her': round(float(cp1 @ cher), 3), 'p301_vs_her': round(float(cp2 @ cher), 3), 'p345_vs_p301': round(float(cp1 @ cp2), 3),
         'picks': {}}
    for L, xs in lines.items():
        E = np.stack([emb(x) for x in xs]); c = unit(E.sum(0))
        lo = loo(E)
        wins = []
        for i, x in enumerate(xs):
            for t, s in windows(x):
                wins.append((i + 1, t, float(emb(s) @ c)))
        ws = np.array([w[2] for w in wins])
        worst = sorted(wins, key=lambda w: w[2])[:3]
        o['picks'][L] = {'vs_her_refs': round(float(c @ cher), 3), 'vs_starting_point': round(float(c @ csp), 3),
                         'vs_p345': round(float(c @ cp1), 3), 'vs_p301': round(float(c @ cp2), 3),
                         'line_loo': [round(v, 3) for v in lo], 'line_loo_min': round(float(min(lo)), 3),
                         'line_loo_min_line': int(np.argmin(lo)) + 1,
                         'per_line_vs_her_max': round(float(np.max(E @ cher)), 3),
                         'windows_n': len(wins), 'windows_vs_centroid_median': round(float(np.median(ws)), 3),
                         'windows_vs_centroid_p5': round(float(np.percentile(ws, 5)), 3),
                         'windows_worst3': [[w[0], w[1], round(w[2], 3)] for w in worst]}
    for L1 in 'ABC':
        for L2 in 'ABC':
            if L1 < L2:
                o[f'{L1}_vs_{L2}'] = None
    cents = {L: unit(np.stack([emb(x) for x in xs]).sum(0)) for L, xs in lines.items()}
    for L1 in 'ABC':
        for L2 in 'ABC':
            if L1 < L2: o[f'{L1}_vs_{L2}'] = round(float(cents[L1] @ cents[L2]), 3)
    res['models'][os.path.basename(m)] = o
    print(os.path.basename(m), json.dumps({k2: v for k2, v in o.items() if k2 != 'starting_point_windows_vs_her_refs'}), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
print('SPK-DONE')
