"""voice10 VERIFY gates: does any packed line contain a verbatim (unprocessed) piece of her source references?
Normalised cross-correlation of every 1 s chunk of her 20 reference clips against every packed line (16 kHz).
A verbatim copy gives ~1.0; unrelated speech stays well under 0.3.
Control: the same chunks against her own reference clips (must find 1.0) and against the Starting_point clip.
Usage: python -I copycheck.py refs_dir work_dir starting_point.mp3 out.json"""
import glob, json, os, subprocess, sys
import numpy as np

R, W, SP, OUT = sys.argv[1:5]


def ld(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


refs = {os.path.basename(p)[:-4]: ld(p) for p in sorted(glob.glob(f'{R}/*.wav'))}
chunks = []
for rn, r in refs.items():
    for a in range(0, len(r) - 16000 + 1, 16000):
        q = r[a:a + 16000] - r[a:a + 16000].mean()
        if np.std(q) > 1e-4: chunks.append((rn, a / 16000, q / np.linalg.norm(q)))
targets = {f'{X}_l{i:02d}': ld(f'{W}/{X}_l{i:02d}_16k.wav') for X in 'ABC' for i in range(1, 11)}
targets['CONTROL_her_ref_v9r_026'] = refs['v9r_026']
targets['Starting_point'] = ld(SP)
L = 16000
res = {}
for tn, x in targets.items():
    nf = 1 << (len(x) + L - 1).bit_length()
    X = np.fft.rfft(x, nf)
    c2 = np.concatenate([[0.0], np.cumsum(x ** 2)])
    e = np.sqrt(c2[L:] - c2[:-L]) + 1e-9  # energy of each length-L window, len(x)-L+1
    best = (0.0, None, None)
    for rn, a, q in chunks:
        cc = np.fft.irfft(X * np.conj(np.fft.rfft(q, nf)), nf)[:len(x) - L + 1]
        nc = np.abs(cc) / e
        k = int(np.argmax(nc))
        if nc[k] > best[0]: best = (float(nc[k]), rn, a)
    res[tn] = {'max_ncc': round(best[0], 3), 'ref': best[1], 'ref_chunk_s': best[2]}
    print(tn, res[tn], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
