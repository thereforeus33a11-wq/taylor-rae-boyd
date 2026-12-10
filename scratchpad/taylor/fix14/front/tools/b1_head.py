import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *


def visor_ghost(B):
    """faint horizontal line across the centre bang strand at y 208-210 (where the visor edge was)."""
    out = B.copy(); g = L(B)
    for x in range(801, 836):
        if g[207, x] < 150 or g[211, x] < 150: continue
        for y in (208, 209, 210):
            ref = (B[207, x] * (211 - y) + B[211, x] * (y - 207)) / 4.0
            out[y, x] = ref
    return out
