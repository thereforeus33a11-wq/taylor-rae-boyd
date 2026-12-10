"""Smooth displacement warps with cv2.remap. A displacement field D moves content: out(p) = in(p - D(p))."""
import numpy as np, cv2
import canon as C


def remap_roi(img, roi, dx, dy, interp=cv2.INTER_CUBIC):
    """Warp only inside roi=(x0,y0,x1,y1); dx,dy are float arrays of the roi's shape (content displacement)."""
    x0, y0, x1, y1 = roi
    pad = int(np.ceil(max(np.abs(dx).max(), np.abs(dy).max()))) + 3
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(C.W, x1 + pad), min(C.H, y1 + pad)
    src = img[Y0:Y1, X0:X1].astype(np.float32)
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    mx = (gx - dx - X0).astype(np.float32)
    my = (gy - dy - Y0).astype(np.float32)
    w = cv2.remap(src, mx, my, interp, borderMode=cv2.BORDER_REFLECT)
    out = img.copy()
    out[y0:y1, x0:x1] = np.clip(np.rint(w), 0, 255).astype(np.uint8)
    return out


def bulge_field(roi, centres, normals, amp=1.0, s_along=3.0, s_across=2.0):
    """Sum of small outward pushes: each centre (x,y) on an outline pushes along its unit normal by amp px,
    with gaussian falloff along the outline (s_along) and across it (s_across)."""
    x0, y0, x1, y1 = roi
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx = np.zeros(gx.shape, np.float32); dy = np.zeros(gx.shape, np.float32)
    for (cx, cy), (nx, ny) in zip(centres, normals):
        tx, ty = -ny, nx
        rx, ry = gx - cx, gy - cy
        along = rx * tx + ry * ty
        across = rx * nx + ry * ny
        w = amp * np.exp(-along ** 2 / (2 * s_along ** 2)) * np.exp(-across ** 2 / (2 * s_across ** 2))
        dx += w * nx; dy += w * ny
    return dx, dy
