"""Foreground (figure) mask by distance from the local background colour. Read-only."""
import numpy as np, cv2, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/tools')
from crop import P
def fgmask(key, box, thr=40, bgsample=None):
    im = cv2.imread(P[key]).astype(int)
    x0, y0, x1, y1 = box
    sub = im[y0:y1, x0:x1]
    if bgsample is None:
        # background: per-row median of left/right 20 px strips of the box (sky gradient in af7)
        L = sub[:, :20]; R = sub[:, -20:]
        bg = np.median(np.concatenate([L, R], 1), axis=1)[:, None, :]
    else:
        bg = np.array(bgsample)[None, None, :]
    d = np.sqrt(((sub - bg) ** 2).sum(2))
    return (d > thr).astype(np.uint8)
