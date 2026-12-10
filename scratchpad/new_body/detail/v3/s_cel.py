"""Stage 2: bring T5's cel planes back on the arms (forearms + elbow crooks), keeping A's warm colours."""
import numpy as np, cv2
from common import *

def cel_stage(OUT, strength=0.8, contrast=1.3, dbg=None):
    OUT = OUT.copy()
    Lt = tolab(T)[..., 0]
    Lo = tolab(OUT)[..., 0]
    for comp in (ARM_L, ARM_R):
        sk = comp & (Lt > 58) & skin.astype(bool)
        # lines (T5 contour/interior ink) are left alone
        line = cv2.dilate(((Lt < 58) & cv2.dilate(comp.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        sk &= ~line
        ys, xs = np.nonzero(sk); y0, y1, x0, x1 = ys.min() - 8, ys.max() + 9, xs.min() - 8, xs.max() + 9
        sl = (slice(y0, y1), slice(x0, x1))
        lt = cv2.bilateralFilter(Lt[sl].astype(np.float32), 7, 4.0, 3.0)
        lt = cv2.medianBlur(np.clip(lt * 2.5, 0, 255).astype(np.uint8), 5).astype(np.float32) / 2.5
        m = sk[sl]
        vals = lt[m].reshape(-1, 1).astype(np.float32)
        crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.1)
        _, lab_k, cen = cv2.kmeans(vals, 4, None, crit, 5, cv2.KMEANS_PP_CENTERS)
        order = np.argsort(cen[:, 0]); rank = np.zeros(4, int); rank[order] = np.arange(4)
        labels = np.full(m.shape, -1, int); labels[m] = rank[lab_k[:, 0]]
        # clean the label map: majority filter (mode) per label via blurred one-hot
        oh = np.stack([gblur((labels == k).astype(np.float32), 2.4) for k in range(4)], -1)
        labels2 = np.where(m, oh.argmax(-1), -1)
        # label-aware smoothing of OUT inside each plane (normalised Gaussian), then soft (anti-aliased) recombination
        Osl = OUT[sl]
        acc = np.zeros_like(Osl); wsum = np.zeros(m.shape, np.float32)
        for k in range(4):
            mk = (labels2 == k).astype(np.float32)
            if mk.sum() < 10: continue
            num = np.stack([gblur(Osl[..., c] * mk, 7.0) for c in range(3)], -1)
            den = gblur(mk, 7.0)
            avg = num / np.maximum(den[..., None], 1e-4)
            wk = gblur(mk, 1.0)
            acc += avg * wk[..., None]; wsum += wk
        cel = acc / np.maximum(wsum[..., None], 1e-4)
        # more plane contrast than A (the owner wants the definition to read): scale the step below the lit plane
        cl = tolab(cel); ref = np.percentile(cl[..., 0][m], 88)
        refab = np.median(cl[..., 1:][m & (cl[..., 0] > ref - 1.5)], 0)
        below = np.clip((ref - cl[..., 0]) / 3.0, 0, 1)[..., None]
        refv = np.concatenate([[ref], refab])
        cl = cl + below * (contrast - 1) * (cl - refv)
        cel = fromlab(cl)
        # T5's small creases (crook V, muscle-edge dips) are kept as A's pixels, redrawn later
        ltr = Lt[sl].astype(np.float32)
        bh = cv2.morphologyEx(ltr, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) - ltr
        crease = gblur((bh > 4.5).astype(np.float32), 1.2)
        # strength fades out near the lines and the tee/cuff edges so contours keep their own pixels
        dl = cv2.distanceTransform((~line[sl]).astype(np.uint8), cv2.DIST_L2, 3)
        a = strength * np.clip((dl - 1.0) / 3.0, 0, 1) * m * (wsum > 0.5) * (1 - np.clip(crease * 1.5, 0, 1))
        a = gblur(a, 0.8) * m
        OUT[sl] = Osl + a[..., None] * (cel - Osl)
        if dbg is not None: dbg.append((sl, labels2))
    return OUT
