"""Gentle shading flatten inside the warped tee zone: removes mid-scale light/dark
blobs and bands left over from the bust (keeps grain < ~5 px and broad trend)."""
import numpy as np, cv2
from scipy.ndimage import gaussian_filter, binary_erosion, distance_transform_edt

def mblur(v, m, s):
    num = gaussian_filter(v * m, s); den = gaussian_filter(m, s)
    return num / np.maximum(den, 1e-6)

def flatten(out, zone, front_edge_dist, strength=0.7, s_lo=5, s_hi=30, edge_keep=6):
    """out: float HxWx3 (front-left frame). zone: bool HxW where flattening may act."""
    lum = out.mean(-1)
    neutral = np.abs(out[..., 0] - out[..., 2]) < 12
    tee = (lum < 75) & neutral & zone
    tee = binary_erosion(tee, iterations=2)
    m = tee.astype(float)
    lo = mblur(lum, m, s_lo); hi = mblur(lum, m, s_hi)
    adj = lo - hi
    # weight: inside tee, away from the front edge, away from zone border
    w = gaussian_filter(m, 2.0)
    zd = distance_transform_edt(zone)
    w *= np.clip(zd / 12.0, 0, 1)
    w *= np.clip((front_edge_dist - edge_keep) / 6.0, 0, 1)
    res = out - (strength * adj * w)[..., None]
    res[~zone] = out[~zone]
    return np.clip(res, 0, 255), adj, w
