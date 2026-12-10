"""Move the head layer up by an integer number of pixels (no resampling), through the A-D head-scale code:
inside the context, headscale.scale_layer does an integer translation, map_pt maps (x, y) -> (x, y - dy) and
strand_join joins the strand to the moved strand end. Call the head-scale function with s=1.0."""
import numpy as np, cv2
import base  # noqa: F401
import canon as C, headscale as HS


def _shift_layer(dy):
    def scale_layer(rgb, alpha, s, anchor, out_box):
        X0, Y0, X1, Y1 = out_box
        h, w = alpha.shape
        assert (X0, Y0) == (0, 0) and (X1, Y1) == (w, h)
        rgb = rgb.astype(np.float32); alpha = alpha.astype(np.float32)
        ro = np.zeros_like(rgb); ao = np.zeros_like(alpha)
        ro[:h - dy] = rgb[dy:]; ao[:h - dy] = alpha[dy:]
        ro = np.where(ao[..., None] > 1e-3, ro, 0)
        return np.clip(ro, 0, 255), np.clip(ao, 0, 1)
    return scale_layer


def _strand_join(dy):
    def strand_join(src, ext, y_split, y_end, s, anchor, shape=(C.H, C.W), ramp_in=3.0):
        """As headscale.strand_join, for a pure upward move by dy: rows [y_split, y_end) are stretched so the
        top meets the moved strand end (y_split - dy) and the bottom stays where it is."""
        ys_new = float(y_split - dy)
        ys = np.array(sorted(ext)); cs = np.array([ext[y][2] for y in ys])
        Y0 = int(np.floor(ys_new)) - 2; Y1 = y_end
        xs_all = [e[0] for e in ext.values() if e] + [e[1] for e in ext.values() if e]
        X0 = int(min(xs_all)) - 16; X1 = int(max(xs_all)) + 16
        gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        y_src = y_split + (gy - ys_new) * (y_end - y_split) / float(y_end - ys_new)
        y_src = np.clip(y_src, y_split - 2, y_end).astype(np.float32)
        x_src = gx.astype(np.float32)
        m = HS.strand_mask(ext).astype(np.float32)
        mm = cv2.remap(m, x_src, y_src, cv2.INTER_LINEAR, borderValue=0)
        rgb = cv2.remap(src.astype(np.float32), x_src, y_src, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        onset = np.clip((gy - (ys_new - 1.5)) / ramp_in, 0, 1)
        al = np.clip(mm, 0, 1) * onset
        RGB = np.zeros(shape + (3,), np.float32); A = np.zeros(shape, np.float32)
        RGB[Y0:Y1, X0:X1] = rgb; A[Y0:Y1, X0:X1] = al
        return RGB, A, dict(moved_end_y=ys_new, rows=(Y0, Y1))
    return strand_join


class HeadShift:
    def __init__(self, dy):
        assert int(dy) == dy and dy > 0
        self.dy = int(dy)

    def __enter__(self):
        self._sl, self._mp, self._sj = HS.scale_layer, HS.map_pt, HS.strand_join
        dy = self.dy
        HS.scale_layer = _shift_layer(dy)
        HS.map_pt = lambda p, s, anchor: (float(p[0]), float(p[1]) - dy)
        HS.strand_join = _strand_join(dy)
        return self

    def __exit__(self, *a):
        HS.scale_layer, HS.map_pt, HS.strand_join = self._sl, self._mp, self._sj
