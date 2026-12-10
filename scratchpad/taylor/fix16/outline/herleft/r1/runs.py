"""python3 runs.py IMG axis(row|col) a0 a1 step lo hi  -> dark runs (L<110) per row (x ranges) or per column (y ranges)"""
import sys, numpy as np, cv2
img = cv2.imread(sys.argv[1])[:, :, ::-1].astype(float)
L = img @ [0.2126, 0.7152, 0.0722]
ax = sys.argv[2]; a0, a1, st, lo, hi = map(int, sys.argv[3:8])
thr = float(sys.argv[8]) if len(sys.argv) > 8 else 110
for a in range(a0, a1 + 1, st):
    v = L[a, lo:hi] if ax == "row" else L[lo:hi, a]
    on = v < thr
    runs = []; i = 0
    while i < len(v):
        if on[i]:
            j = i
            while j + 1 < len(v) and on[j + 1]: j += 1
            seg = np.clip(140 - v[i:j + 1], 0, None)
            c = lo + i + (np.arange(j - i + 1) * seg).sum() / max(seg.sum(), 1e-6)
            runs.append(f"{lo+i}-{lo+j}(c{c:.1f},m{int(v[i:j+1].min())})")
            i = j + 1
        else:
            i += 1
    print(a, " ".join(runs))
