"""Smooth displacement fields by harmonic interpolation (Laplace equation with fixed values on constraint
pixels). Used for option D's neck lift (head + choker up 12 px, neck below the choker stretched) and shoulder
widening. Constraint pixels get exactly their value (0 = untouched, byte-identical after the remap)."""
import numpy as np, cv2
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import canon as C


def solve(roi, cons_mask, cons_val):
    """roi=(x0,y0,x1,y1); cons_mask/cons_val are ROI-sized arrays. Border pixels of the roi are constrained to 0
    unless cons_mask already constrains them. Returns the ROI field (float64)."""
    x0, y0, x1, y1 = roi
    h, w = y1 - y0, x1 - x0
    cm = cons_mask.copy(); cv = np.where(cons_mask, cons_val, 0.0).astype(np.float64)
    border = np.zeros((h, w), bool); border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    add = border & ~cm
    cm |= add; cv[add] = 0.0
    free = ~cm
    idx = -np.ones((h, w), np.int64); n = int(free.sum()); idx[free] = np.arange(n)
    rows, cols, vals = [], [], []
    b = np.zeros(n)
    fy, fx = np.where(free)
    k = idx[fy, fx]
    rows.append(k); cols.append(k); vals.append(np.full(n, 4.0))
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ny, nx = fy + dy, fx + dx
        nb_free = free[ny, nx]
        rows.append(k[nb_free]); cols.append(idx[ny[nb_free], nx[nb_free]]); vals.append(np.full(int(nb_free.sum()), -1.0))
        nc = ~nb_free
        np.add.at(b, k[nc], cv[ny[nc], nx[nc]])
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    sol = spla.spsolve(A.tocsc(), b)
    out = cv.copy(); out[free] = sol
    return out


def apply(img, roi, dx, dy, interp=cv2.INTER_CUBIC, eps=1e-3):
    """out(p) = in(p - D(p)) inside roi; pixels with |D| < eps keep their exact value."""
    x0, y0, x1, y1 = roi
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    mx = (gx - dx).astype(np.float32); my = (gy - dy).astype(np.float32)
    w = cv2.remap(img.astype(np.float32), mx, my, interp, borderMode=cv2.BORDER_REFLECT)
    out = img.copy()
    moved = (np.abs(dx) > eps) | (np.abs(dy) > eps)
    sub = out[y0:y1, x0:x1].astype(np.float32)
    sub[moved] = w[moved]
    out[y0:y1, x0:x1] = np.clip(np.rint(sub), 0, 255).astype(np.uint8)
    return out, moved


def poly(pts, shape):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts, np.float64)).astype(np.int32)], 1)
    return m > 0
