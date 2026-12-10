"""Safe membrane fill: hole components with no known 4-neighbour get their non-hole ring as Dirichlet values;
any remaining NaN keeps the original pixel."""
import numpy as np
from scipy import ndimage as ndi
import clean as cleanmod

_orig = cleanmod.membrane_fill
FOUR = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)


def safe_membrane_fill(img, hole, known):
    hole = np.asarray(hole, bool)
    if not hole.any():
        return img
    known = np.asarray(known, bool) & ~hole
    lab, n = ndi.label(hole, structure=FOUR)
    touch = ndi.binary_dilation(known, structure=FOUR) & hole
    okc = np.zeros(n + 1, bool)
    okc[np.unique(lab[touch])] = True
    bad = ~okc[1:]
    if bad.any():
        known = known.copy()
        badm = np.isin(lab, np.nonzero(bad)[0] + 1)
        known |= ndi.binary_dilation(badm, structure=FOUR) & ~hole
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        out = _orig(img, hole, known)
    nanm = ~np.isfinite(out).all(-1)
    if nanm.any():
        out = out.copy()
        out[nanm] = img[nanm]
    return out


def install():
    cleanmod.membrane_fill = safe_membrane_fill
