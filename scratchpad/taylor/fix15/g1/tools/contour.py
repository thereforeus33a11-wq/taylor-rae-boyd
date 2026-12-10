"""Leg contour x per row: outer edge of the outline ink on each side of one leg. Read-only."""
import sys, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/tools')
from crop import P
from PIL import Image
_c = {}
def arr(key):
    if key not in _c: _c[key] = np.array(Image.open(P[key]).convert('RGB')).astype(int)
    return _c[key]
def legrows(key, xl, xr, y0, y1, thr=90):
    """for rows y0..y1, scanning inward from xl (left) and xr (right): first ink pixel"""
    a = arr(key); L = a.mean(2); out = []
    for y in range(y0, y1):
        row = L[y, xl:xr]; idx = np.nonzero(row < thr)[0]
        if len(idx) == 0: out.append((y, None, None)); continue
        out.append((y, xl + idx[0], xl + idx[-1]))
    return out
if __name__ == '__main__':
    key = sys.argv[1]; xl, xr, y0, y1 = map(int, sys.argv[2:6]); step = int(sys.argv[6]) if len(sys.argv) > 6 else 5
    for y, a, b in legrows(key, xl, xr, y0, y1)[::step]:
        print(y, a, b, (b - a) if a is not None else None)
