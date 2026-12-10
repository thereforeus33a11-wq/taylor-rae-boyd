"""Trial G3: the face/head window (final 1x coordinates of final_E2_MB.png, 1936x2903).
CORE   full-strength face window: face, lashes, lids, brows, freckles, nose, lips, fangs, both ear hoops, the hair line
       around the face (bangs over the forehead and eyes, the side hair at the cheeks, the shaved side's edge).
FEATHER 16 px at 1x = 32 px at 2x, outward from CORE (smoothstep); weight 0 beyond.
REGION the pod redraw / lock grid: CORE + feather + 24 px context (the lock's filters never reach past it)."""
import numpy as np
CORE = (850, 232, 1086, 470)          # x0, y0, x1, y1 (1x, exclusive end)
FEATHER_2X = 32
FEATHER_1X = FEATHER_2X // 2
OUTER = (CORE[0] - FEATHER_1X, CORE[1] - FEATHER_1X, CORE[2] + FEATHER_1X, CORE[3] + FEATHER_1X)
REGION = (OUTER[0] - 24, OUTER[1] - 24, OUTER[2] + 24, OUTER[3] + 24)


def alpha2x(ox, oy, w2, h2):
    """Window weight on a 2x grid whose (0,0) pixel is 1x point (ox, oy). Pixel centres at 2x: ox + (i + 0.5) / 2."""
    xs = ox + (np.arange(w2) + 0.5) / 2.0; ys = oy + (np.arange(h2) + 0.5) / 2.0
    def ramp(v, a, b):   # 1 inside [a, b], smoothstep to 0 over FEATHER_1X outside
        d = np.maximum(np.maximum(a - v, v - b), 0) / FEATHER_1X
        t = np.clip(1 - d, 0, 1); return t * t * (3 - 2 * t)
    ax = ramp(xs, CORE[0], CORE[2]); ay = ramp(ys, CORE[1], CORE[3])
    return (ay[:, None] * ax[None, :]).astype(np.float32)
