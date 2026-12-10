"""CPU renderer for rig2 pieces: skinned triangle meshes, painter's order by z, 8-bit GPU-style blend.

Each piece is warped on its own into a buffer (assignment, not blending, so a seam inside one piece
never doubles its alpha), then the pieces are blended back to front. The result keeps, per piece,
its warped alpha in a bounding box, and a per-pixel label of the topmost opaque piece.

Pixel convention: pixel (x, y) has its centre at (x + 0.5, y + 0.5) in frame px; mesh `v` and `uv`
are in the same corner-origin px. At rest (identity skinning) a piece reproduces a straight paste
of its rect at frameRect exactly.
"""
import numpy as np

from ck_pose import forward, skin_vertices, piece_depth, SwitchState

OPAQUE = 0.5


def _bilinear(tex, u, v):
    """tex HxWxC float, u/v arrays in texel-centre coords (0 = centre of the first texel). Outside -> 0."""
    h, w = tex.shape[:2]
    x0 = np.floor(u).astype(np.int64)
    y0 = np.floor(v).astype(np.int64)
    fx = (u - x0)[:, None]
    fy = (v - y0)[:, None]
    out = np.zeros((u.shape[0], tex.shape[2]), dtype=np.float32)
    for dx, dy, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        xs = x0 + dx
        ys = y0 + dy
        ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
        if ok.any():
            out[ok] += (wt[ok] * tex[ys[ok], xs[ok]]).astype(np.float32)
    return out


def warp_piece(tex, uv_local, dst, tri, frame, extra=None):
    """Warp texture by triangles. uv_local: texel coords (corner origin) inside tex; dst: frame px.

    Returns (x0, y0, buf HxWxC) or None if off-frame. extra: optional HxWxK float channels sampled the same way
    (e.g. a mask in the piece's texture space)."""
    W, H = frame
    if extra is not None:
        tex = np.concatenate([tex, extra.astype(np.float32)], axis=2)
    if len(tri) == 0:
        return None
    xmin = int(np.floor(max(dst[:, 0].min(), 0)))
    xmax = int(np.ceil(min(dst[:, 0].max(), W)))
    ymin = int(np.floor(max(dst[:, 1].min(), 0)))
    ymax = int(np.ceil(min(dst[:, 1].max(), H)))
    if xmax <= xmin or ymax <= ymin:
        return None
    bh, bw = ymax - ymin, xmax - xmin
    gx = np.arange(xmin, xmax) + 0.5
    gy = np.arange(ymin, ymax) + 0.5
    su = np.zeros((bh, bw))
    sv = np.zeros((bh, bw))
    hit = np.zeros((bh, bw), bool)
    D = dst[tri]  # T x 3 x 2
    S = uv_local[tri]
    bx0 = np.maximum(np.floor(D[:, :, 0].min(1)).astype(int), xmin) - xmin
    bx1 = np.minimum(np.ceil(D[:, :, 0].max(1)).astype(int), xmax) - xmin
    by0 = np.maximum(np.floor(D[:, :, 1].min(1)).astype(int), ymin) - ymin
    by1 = np.minimum(np.ceil(D[:, :, 1].max(1)).astype(int), ymax) - ymin
    x1, y1 = D[:, 0, 0], D[:, 0, 1]
    x2, y2 = D[:, 1, 0], D[:, 1, 1]
    x3, y3 = D[:, 2, 0], D[:, 2, 1]
    det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    eps = -1e-7
    for t in range(len(tri)):
        if bx1[t] <= bx0[t] or by1[t] <= by0[t] or abs(det[t]) < 1e-12:
            continue
        px = gx[bx0[t]:bx1[t]][None, :]
        py = gy[by0[t]:by1[t]][:, None]
        l1 = ((y2[t] - y3[t]) * (px - x3[t]) + (x3[t] - x2[t]) * (py - y3[t])) / det[t]
        l2 = ((y3[t] - y1[t]) * (px - x3[t]) + (x1[t] - x3[t]) * (py - y3[t])) / det[t]
        l3 = 1.0 - l1 - l2
        inside = (l1 >= eps) & (l2 >= eps) & (l3 >= eps)
        if not inside.any():
            continue
        St = S[t]
        sl = (slice(by0[t], by1[t]), slice(bx0[t], bx1[t]))
        su[sl] = np.where(inside, l1 * St[0, 0] + l2 * St[1, 0] + l3 * St[2, 0], su[sl])
        sv[sl] = np.where(inside, l1 * St[0, 1] + l2 * St[1, 1] + l3 * St[2, 1], sv[sl])
        hit[sl] |= inside
    buf = np.zeros((bh, bw, tex.shape[2]), dtype=np.float32)
    if hit.any():
        buf[hit] = _bilinear(tex, su[hit] - 0.5, sv[hit] - 0.5)
    return xmin, ymin, buf


class Frame:
    """One rendered frame."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.layers = []  # (piece, z, depth, x0, y0, buf RGBA[+extra])
        self.rgb = None
        self.label = None  # int index into layers of the topmost opaque piece, -1 = none
        self.ids = []
        self._idx = None

    def alpha_full(self, k):
        p, z, d, x0, y0, buf = self.layers[k]
        a = np.zeros((self.H, self.W), dtype=np.float32)
        h, w = buf.shape[:2]
        a[y0:y0 + h, x0:x0 + w] = buf[..., 3]
        return a

    def extra_full(self, k, ch=4):
        p, z, d, x0, y0, buf = self.layers[k]
        a = np.zeros((self.H, self.W), dtype=np.float32)
        if buf.shape[2] <= ch:
            return a
        h, w = buf.shape[:2]
        a[y0:y0 + h, x0:x0 + w] = buf[..., ch]
        return a

    def mask_in(self, k, box, thr=OPAQUE):
        """Layer k's alpha >= thr inside box (x0, y0, x1, y1), as a bool array of the box's size."""
        X0, Y0, X1, Y1 = box
        out = np.zeros((Y1 - Y0, X1 - X0), bool)
        p, z, d, x0, y0, buf = self.layers[k]
        h, w = buf.shape[:2]
        ix0, iy0, ix1, iy1 = max(X0, x0), max(Y0, y0), min(X1, x0 + w), min(Y1, y0 + h)
        if ix1 > ix0 and iy1 > iy0:
            out[iy0 - Y0:iy1 - Y0, ix0 - X0:ix1 - X0] = buf[iy0 - y0:iy1 - y0, ix0 - x0:ix1 - x0, 3] >= thr
        return out

    def box_of(self, ks, pad=0):
        xs0, ys0, xs1, ys1 = [], [], [], []
        for k in ks:
            p, z, d, x0, y0, buf = self.layers[k]
            xs0.append(x0); ys0.append(y0); xs1.append(x0 + buf.shape[1]); ys1.append(y0 + buf.shape[0])
        return (max(min(xs0) - pad, 0), max(min(ys0) - pad, 0), min(max(xs1) + pad, self.W), min(max(ys1) + pad, self.H))

    def index(self, pid):
        if self._idx is None or len(self._idx) != len(self.layers):
            self._idx = {L[0].id: k for k, L in enumerate(self.layers)}
        return self._idx.get(pid, -1)


def select_pieces(rig, stack=None, hide=(), show_variants=()):
    """Pieces drawn for a wardrobe stack. stack: dict garment -> state (None = nude)."""
    stack = stack or {}
    out = []
    for p in rig.pieces:
        if p.id in hide:
            continue
        if p.kind == 'outfit':
            if p.garment not in stack:
                continue
            if p.state is not None and p.state != stack[p.garment]:
                continue
        if p.kind == 'variant' and p.id not in show_variants:
            continue
        if p.kind == 'map':
            continue  # fade-in maps are drawn at their drive's opacity; 0 at rest, not part of these checks
        out.append(p)
    return out


def render(rig, dmap, pose, stack=None, switches=None, extras=None, part=None, rest_mode=False, compose=True, cache=None):
    """Render a pose. switches: a SwitchState already advanced to this pose (else built from P_art and the pose).

    extras: {piece_id: HxWxK float array in the piece's texture space}, sampled with the piece.
    rest_mode: skip skinning (straight paste geometry); used by the recomposite check."""
    part = part if part is not None else rig_part(rig, dmap, pose)
    if switches is None:
        switches = SwitchState(rig, part)
        switches.update(pose)
    hide, shown = switches.hidden_by_variants(rig)
    pieces = select_pieces(rig, stack, hide, shown)
    posed = forward(rig, dmap, pose, part)
    W, H = rig.frame
    F = Frame(W, H)
    F.posed = posed
    for p in pieces:
        key = None
        if cache is not None:
            # a piece's warp depends only on its bones' transforms (and the extra channels): reuse it when unchanged
            ms = b''.join(np.round(posed.M[b], 9).tobytes() for b in p.skin_bones) if not rest_mode else b'rest'
            key = (ms, id(extras.get(p.id)) if extras else None, bool(extras))
            hit = cache.get(p.id)
            if hit is not None and hit[0] == key:
                r = hit[1]
                if r is not None:
                    F.layers.append((p, switches.z_of(p), piece_depth(rig, p, posed), r[0], r[1], r[2]))
                continue
        tex = rig.piece_texture(p)
        uvl = p.uv - np.array([p.rect[0], p.rect[1]], dtype=np.float64)
        dst = p.v if rest_mode else skin_vertices(rig, p, posed)
        ex = extras.get(p.id) if extras else None
        if ex is None and extras:
            k = next(iter(extras.values())).shape[2]
            ex = np.zeros(tex.shape[:2] + (k,), np.float32)
        r = warp_piece(tex, uvl, dst, p.tri, (W, H), ex)
        if cache is not None:
            cache[p.id] = (key, r)
        if r is None:
            continue
        F.layers.append((p, switches.z_of(p), piece_depth(rig, p, posed), r[0], r[1], r[2]))
    _clip(rig, F, posed)
    order = sorted(range(len(F.layers)), key=lambda k: (F.layers[k][1], k))
    F.layers = [F.layers[k] for k in order]
    F.ids = [L[0].id for L in F.layers]
    F._idx = None
    if compose:
        _compose(F, rig.bg)
    return F


def spline_points(face, name):
    """The face-block points a spline name binds to (W0a SCHEMA §4: lidUpper_R -> lidSplines.R.upper,
    lipUpperInner -> lipColumns.upperInner), or None."""
    import re
    m = re.match(r'^lid(Upper|Lower)_([LR])$', name or '')
    if m:
        eye = (face.get('lidSplines') or {}).get(m.group(2))
        pts = eye.get(m.group(1).lower()) if isinstance(eye, dict) else None
        return pts if isinstance(pts, list) and pts else None
    if name and name.startswith('lip') and len(name) > 3:
        pts = (face.get('lipColumns') or {}).get(name[3].lower() + name[4:])
        return pts if isinstance(pts, list) and pts else None
    return None


def stencil_mask(rig, F, posed, name):
    """W0a's face stencil `name` ({upper, lower} spline names) at this pose: the region between the two splines, each
    carried by the bone of the piece bound to it (`spline`), else by the head. (mask, defined?)."""
    from PIL import Image, ImageDraw
    m = np.zeros((F.H, F.W), bool)
    face = rig.doc.get('face') or {}
    st = (face.get('stencils') or {}).get(name)
    if not isinstance(st, dict):
        return m, False
    lines = []
    for key in ('upper', 'lower'):
        pts = spline_points(face, st.get(key))
        if pts is None:
            return m, False
        bone = next((p.bone for p in rig.pieces if p.raw.get('spline') == st.get(key)), 'head')
        P = np.asarray(pts, float)
        if bone in posed.M:
            P = posed.apply(bone, P)
        lines.append(P)
    poly = np.vstack([lines[0], lines[1][::-1]])
    img = Image.new('1', (F.W, F.H), 0)
    ImageDraw.Draw(img).polygon([tuple(q) for q in poly], fill=1, outline=0)
    m = np.array(img, bool)
    # the polygon's outline pixels count as inside in PIL even with zero area: keep only pixels with real width
    if len(poly) >= 3:
        x, y = poly[:, 0], poly[:, 1]
        area = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
        if area < 0.5:
            m[:] = False
    return m, True


def _clip(rig, F, posed):
    """A piece with clip {stencil, invert} keeps its alpha only inside the stencil (outside it with invert). An
    undefined stencil draws nothing here and is a failure in the hidden-parts check."""
    if not any(L[0].clip for L in F.layers):
        return
    F.stencils = {}
    out = []
    for L in F.layers:
        p, z, d, x0, y0, buf = L
        if p.clip and p.clip.get('stencil'):
            name = p.clip['stencil']
            if name not in F.stencils:
                F.stencils[name] = stencil_mask(rig, F, posed, name)
            m, defined = F.stencils[name]
            if defined and p.clip.get('invert'):
                m = ~m
            h, w = buf.shape[:2]
            buf = buf.copy()  # the cached warp stays unclipped
            buf[..., 3] *= m[y0:y0 + h, x0:x0 + w]
            L = (p, z, d, x0, y0, buf)
        out.append(L)
    F.layers = out


def _compose(F, bg):
    rgb = np.zeros((F.H, F.W, 3), dtype=np.float64) + np.asarray(bg, dtype=np.float64)
    label = np.full((F.H, F.W), -1, dtype=np.int32)
    for k, (p, z, d, x0, y0, buf) in enumerate(F.layers):
        h, w = buf.shape[:2]
        a = buf[..., 3:4].astype(np.float64)
        src = np.round(buf[..., :3].astype(np.float64) * 255.0)
        sub = rgb[y0:y0 + h, x0:x0 + w]
        # 8-bit store after each layer, as the GPU path in body2d_tools/recomp.py
        rgb[y0:y0 + h, x0:x0 + w] = np.clip(np.round(src * a + sub * (1 - a)), 0, 255)
        lab = label[y0:y0 + h, x0:x0 + w]
        lab[buf[..., 3] >= OPAQUE] = k
    F.rgb = rgb.astype(np.uint8)
    F.label = label


def rig_part(rig, dmap, pose=None):
    """P_art: the view's pArt, else limits art/rest values carried in dmap context (filled by callers)."""
    return dict(getattr(rig, '_part_full', None) or rig.part)
