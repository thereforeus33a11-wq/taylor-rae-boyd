"""Find where each utterance sits in a long recording by log-energy envelope matching.
Reports best r, its offset, and the 99th percentile of r over all other offsets.
Usage: python -I envscan.py <long.wav> <utt.wav> [<utt.wav> ...]
"""
import sys
import numpy as np
import soundfile as sf


def load16(p):
    x, sr = sf.read(p, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    if sr != 16000:
        n = int(round(len(x) * 16000 / sr))
        x = np.interp(np.arange(n) * (sr / 16000), np.arange(len(x)), x)
    return x


def env(x, hop=160):
    n = len(x) // hop
    f = x[: n * hop].reshape(n, hop)
    return np.log(np.mean(f * f, axis=1) + 1e-8)


L = env(load16(sys.argv[1]))
for p in sys.argv[2:]:
    u = env(load16(p))
    m = len(u)
    rs = np.full(len(L) - m, -2.0)
    uz = (u - u.mean()) / (u.std() + 1e-9)
    for s in range(0, len(L) - m):
        w = L[s : s + m]
        sd = w.std()
        if sd > 1e-9:
            rs[s] = float(np.mean((w - w.mean()) / sd * uz))
    b = int(np.argmax(rs))
    mask = np.ones(len(rs), bool)
    mask[max(0, b - m) : b + m] = False
    print(p.split("/")[-1], "best_r", round(rs[b], 3), "at_s", b / 100,
          "others_p99", round(float(np.quantile(rs[mask], 0.99)), 3))
