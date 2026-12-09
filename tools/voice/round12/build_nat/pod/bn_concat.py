"""Concatenate listed wavs into screen clips (help venv): bn_concat.py JOB.json OUTDIR SR
JOB.json = {clip_id: [wav, ...]}; each part -> SR mono, -20 LUFS, peak <= -1 dBFS, 0.5 s gaps."""
import json, os, sys
import numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
job = json.load(open(sys.argv[1])); out = sys.argv[2]; SR = int(sys.argv[3]); os.makedirs(out, exist_ok=True)
meter = pyln.Meter(SR); gap = np.zeros(int(0.5 * SR), dtype=np.float32)
for cid, parts in job.items():
    seq = []
    for p in parts:
        w, sr = sf.read(p, dtype='float32')
        if w.ndim > 1: w = w.mean(1)
        if sr != SR: w = librosa.resample(w, orig_sr=sr, target_sr=SR, res_type='soxr_vhq')
        w = w * 10 ** ((-20.0 - meter.integrated_loudness(w)) / 20); pk = float(np.abs(w).max()); w = w * (0.891 / pk) if pk > 0.891 else w
        seq += [w, gap]
    sf.write(f'{out}/{cid}.wav', np.concatenate(seq[:-1]), SR, subtype='PCM_16')
    print('CLIP', cid, len(parts), flush=True)
