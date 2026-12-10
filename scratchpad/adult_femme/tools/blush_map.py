"""Face blush turned into makeup on the cheekbones: remove the smooth redness by (1 - keep) where keep is a map:
cheekbone ellipses (keep_ell), nose bridge (keep_nose), everything else in the blush box (keep_rest).
Freckles, moles, the under-eye band, lips and piercings are excluded exactly as in blush.masks."""
import numpy as np, cv2
import base  # noqa: F401  (patches canon)
import canon as C, paint as P, blush

ELL = {'front': [((758, 414), (30, 12), -15.0), ((920, 405), (30, 12), 15.0)],
       'hisleft': [((742, 398), (32, 13), -20.0)]}
NOSE = {'front': (818, 378, 868, 445), 'hisleft': (655, 330, 700, 415)}


def ellipse_mask(view, feather_px=8):
    m = np.zeros((C.H, C.W), np.float32)
    for (cx, cy), (rx, ry), ang in ELL[view]:
        e = np.zeros((C.H, C.W), np.uint8)
        cv2.ellipse(e, (int(cx * 4), int(cy * 4)), (int(rx * 4), int(ry * 4)), ang, 0, 360, 255, -1,
                    lineType=cv2.LINE_AA, shift=2)
        m = np.maximum(m, e.astype(np.float32) / 255.0)
    return np.clip(cv2.GaussianBlur(m, (0, 0), feather_px / 2.0), 0, 1), m


def keep_map(view, keep_ell, keep_nose, keep_rest):
    ell_soft, _ = ellipse_mask(view)
    nose = np.zeros((C.H, C.W), np.float32)
    x0, y0, x1, y1 = NOSE[view]
    nose[y0:y1, x0:x1] = 1
    nose = cv2.GaussianBlur(nose, (0, 0), 4)
    k = keep_rest + (keep_nose - keep_rest) * nose
    k = k + (keep_ell - k) * ell_soft
    return np.clip(k, 0, 1).astype(np.float32)


def reduce(a, view, keep_ell=0.55, keep_nose=0.10, keep_rest=0.25, rg_lo=44, rg_hi=58):
    cfg = blush.CFG[view]
    apply, sense, excl = blush.masks(a, view)
    base = P.sample(a, cfg['base_pts'], r=2)
    w = apply * (1 - keep_map(view, keep_ell, keep_nose, keep_rest))
    out, gate = P.reduce_redness(a, cfg['roi'], w, sense, base, 1.0, sigma=6, rg_lo=rg_lo, rg_hi=rg_hi)
    return out, dict(keep=(keep_ell, keep_nose, keep_rest), gate=(rg_lo, rg_hi), base=[round(float(v), 1) for v in base])


NOSE_ROI = {'front': (812, 376, 872, 452), 'hisleft': (640, 318, 712, 425)}


def nose_pass(a, view, frac, rg_lo=30, rg_hi=44):
    """Second, nose-only pass: the first pass's box edge ramp keeps redness on the upper nose bridge, and the
    nose tip sits under the gate. Same exclusions (freckles, ring, outlines), its own box (10 px edge ramp)."""
    cfg = dict(blush.CFG[view]); saved = blush.CFG[view]
    cfg['roi'] = NOSE_ROI[view]
    blush.CFG[view] = cfg
    try:
        apply, sense, excl = blush.masks(a, view)
    finally:
        blush.CFG[view] = saved
    base = P.sample(a, cfg['base_pts'], r=2)
    out, _ = P.reduce_redness(a, cfg['roi'], apply, sense, base, frac, sigma=5, rg_lo=rg_lo, rg_hi=rg_hi)
    return out
