"""Envelope match of utterance vs long recording around a given offset, plus a null baseline.
Usage: python -I envcheck.py <long.wav> <utt> <offset_s>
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
u = env(load16(sys.argv[2]))
off = int(round(float(sys.argv[3]) * 100))
best = (-2, 0)
for d in range(-50, 51):
    s = off + d
    if s < 0 or s + len(u) > len(L):
        continue
    r = np.corrcoef(L[s : s + len(u)], u)[0, 1]
    if r > best[0]:
        best = (r, s)
rng = np.random.default_rng(0)
null = []
for _ in range(300):
    s = int(rng.integers(0, len(L) - len(u)))
    if abs(s - off) < len(u):
        continue
    null.append(np.corrcoef(L[s : s + len(u)], u)[0, 1])
null = np.array(null)
print(sys.argv[2].split("/")[-1], "env_r", round(best[0], 3), "at_s", best[1] / 100,
      "null_mean", round(null.mean(), 3), "null_p99", round(np.quantile(null, 0.99), 3))
