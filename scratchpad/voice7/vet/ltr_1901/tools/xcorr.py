"""Check that each original utterance appears in the sample.
Usage: python -I xcorr.py <sample.wav> <orig1> [<orig2> ...]
"""
import sys
import numpy as np
import soundfile as sf


def load(p, sr_to=16000):
    x, sr = sf.read(p, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    if sr != sr_to:
        n = int(round(len(x) * sr_to / sr))
        t_new = np.arange(n) * (sr / sr_to)
        x = np.interp(t_new, np.arange(len(x)), x)
    return x, sr


s, ssr = load(sys.argv[1])
print("sample sr", ssr, "len_s", round(len(s) / 16000, 3))
for p in sys.argv[2:]:
    o, osr = load(p)
    info = sf.info(p)
    n = len(s) + len(o)
    N = 1 << (n - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(s, N) * np.conj(np.fft.rfft(o, N)), N)[: len(s)]
    lag = int(np.argmax(c))
    seg = s[lag : lag + len(o)]
    r = float(np.corrcoef(seg, o[: len(seg)])[0, 1]) if len(seg) > 100 else float("nan")
    print(p.split("/")[-1], "orig_sr", osr, "subtype", info.subtype, "dur", round(info.duration, 3),
          "offset_s", round(lag / 16000, 3), "r", round(r, 4))
