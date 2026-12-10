"""trace.py: refine a rough guide polyline onto the centre of a line in a source image (restroke.measure)."""
import sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herright/work")
import paint_hr as pb
from restroke import measure


def trace(src, rough, step=6.0, R=5.0, dark_hi=150.0):
    G, _ = pb.dense_curve(np.asarray(rough, float), step=0.5)
    t, n = pb._frame(G)
    c, w = measure(src.astype(np.float32), G, n, R=R, dark_hi=dark_hi)
    P = G + n * c[:, None]
    k = max(1, int(step / 0.5))
    idx = list(range(0, len(P), k))
    if idx[-1] != len(P) - 1:
        idx.append(len(P) - 1)
    return [(round(float(P[i, 0]), 1), round(float(P[i, 1]), 1)) for i in idx], [round(float(w[i]), 2) for i in idx]


if __name__ == "__main__":
    from PIL import Image
    src = np.asarray(Image.open(sys.argv[1]).convert("RGB"), np.float32)
    rough = [tuple(map(float, p.split(","))) for p in sys.argv[2].split(";")]
    P, w = trace(src, rough, step=float(sys.argv[3]) if len(sys.argv) > 3 else 6.0)
    print(";".join(f"{x},{y}" for x, y in P))
    print(w)
