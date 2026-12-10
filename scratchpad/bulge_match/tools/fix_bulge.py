"""Fix A (SPEC.md section 2): his-left jeans front at the crotch, procedural transplant.

Source S(x, y) = mirror(his-right)(x + DX, y) with DX = 5, dy = 0, laid into his-left inside mask M_A.
Rows 1180-1292 take S's front edge, outline and mound shading; from row 1293 down his-left keeps its own
thigh line and the mound's under-shadow fades out by row 1302 (source re-aligned per row so its outline sits
on his-left's outline). S's outline anti-alias is re-matted against his-left's background. A harmonic
colour membrane fitted to the boundary differences evens out the denim tone (applied to denim only).

Usage:
  python3 fix_bulge.py --hisleft L.png --hisright R.png --out OUT.png --mask-out MASK.png \
      [--weight-out W.png] [--json INFO.json]
Inputs are only read. Everything outside the mask is byte-identical to --hisleft.
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import ndtr

sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
                   'bulge_match/measure/tools')
from common import front_edge, luma  # noqa: E402  (read-only helpers)

DX = 5            # his-left x = his-right mirrored x - 5
R0, RJ, R1 = 1180, 1292, 1302   # mask rows; last row whose outline comes from S; last mask row
TOP_RAMP = (1180, 1192)          # interior/outline alpha 0 -> 1
BOT_RAMP = (1290, 1302)          # interior alpha 1 -> 0 for x >= BOT_X
BOT_X = 686
FRONT_PAD = 5                    # mask front limit = target edge - 5
MEMBRANE_MAX = 6.0


def back_limit(y):
    if y <= 1214:
        return 712.0
    if y <= 1244:
        return 712.0 + (701.0 - 712.0) * (y - 1214) / 30.0
    return 701.0


DARK_ERODE = 1.0                 # on his-left's dark line rows (see EDIT_bulge.md)


def feather_params(y):
    """(erode px, blur sigma) of the back feather: soft denim/denim above, crisp on the dark line below."""
    t = np.clip((y - 1240) / 8.0, 0.0, 1.0)
    return 7.0 + (DARK_ERODE - 7.0) * t, 2.0 + (1.0 - 2.0) * t


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def solve_membrane(dom, bval):
    """Harmonic interpolation inside dom (bool) with Dirichlet values bval (dict (y,x)->vec3) on its boundary.
    Boundary = dom pixels with a 4-neighbour outside dom. Returns (H, W, 3) offsets (0 outside dom)."""
    h, w = dom.shape
    off = np.zeros((h, w, 3))
    inner = dom.copy()
    for (y, x) in bval:
        inner[y, x] = False
    idx = -np.ones((h, w), int)
    ys, xs = np.where(inner)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    Am = lil_matrix((n, n))
    rhs = np.zeros((n, 3))
    for k, (y, x) in enumerate(zip(ys, xs)):
        cnt = 0
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if not (0 <= yy < h and 0 <= xx < w) or not dom[yy, xx]:
                continue  # Neumann (free) where the domain simply ends without a Dirichlet value
            cnt += 1
            if idx[yy, xx] >= 0:
                Am[k, idx[yy, xx]] = -1
            else:
                rhs[k] += bval[(yy, xx)]
        Am[k, k] = max(cnt, 1)
    A = Am.tocsr()
    for c in range(3):
        off[ys, xs, c] = spsolve(A, rhs[:, c])
    for (y, x), v in bval.items():
        off[y, x] = v
    return off


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hisleft', required=True)
    ap.add_argument('--hisright', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--mask-out', required=True)
    ap.add_argument('--weight-out')
    ap.add_argument('--json')
    ap.add_argument('--membrane', default='on', choices=['on', 'off'])
    ap.add_argument('--dark-erode', type=float, default=1.0)
    args = ap.parse_args()
    global DARK_ERODE
    DARK_ERODE = args.dark_erode

    A8 = np.asarray(Image.open(args.hisleft).convert('RGB'))
    B8 = np.asarray(Image.open(args.hisright).convert('RGB'))
    A = A8.astype(np.float64)
    Bm = B8[:, ::-1].astype(np.float64)
    H, W = A.shape[:2]
    S = Bm.copy()                       # last DX columns keep the background
    S[:, :W - DX] = Bm[:, DX:]
    LA, LS = luma(A), luma(S)

    fa = front_edge(A, R0 - 20, R1 + 20)
    fb = front_edge(Bm, R0 - 20, R1 + 20)
    fs = {y: fb[y] - DX for y in fb}    # target = his-right mirrored front edge - 5
    T = {y: (fs[y] if y <= RJ else fa[y]) for y in range(R0, R1 + 1)}

    # ---------------------------------------------------------------- mask M_A
    M = np.zeros((H, W), bool)
    Bk = {}
    for y in range(R0, R1 + 1):
        Bk[y] = back_limit(y)
        x0 = int(np.floor(T[y])) - FRONT_PAD
        x1 = int(np.floor(Bk[y]))
        M[y, x0:x1 + 1] = True

    # ---------------------------------------------------------------- per-row source
    Ssrc = S.copy()
    kshift = {}
    for y in range(RJ + 1, R1 + 1):
        k = int(round(fs[y] - fa[y]))
        kshift[y] = k
        if k > 0:
            Ssrc[y, :W - k] = S[y, k:]
        elif k < 0:
            Ssrc[y, -k:] = S[y, :W + k]
    LSs = luma(Ssrc)

    # ---------------------------------------------------------------- weights
    Wt = np.zeros((H, W))
    for y in range(R0, R1 + 1):
        xs = np.arange(W)
        wtop = smoothstep((y - TOP_RAMP[0]) / float(TOP_RAMP[1] - TOP_RAMP[0]))
        e, s = feather_params(y)
        wback = ndtr((Bk[y] - e + 0.5 - xs) / s)
        wback[xs > Bk[y]] = 0.0
        if y <= BOT_RAMP[0]:
            wbot = np.ones(W)
        else:
            r = 1.0 - smoothstep((y - BOT_RAMP[0]) / float(BOT_RAMP[1] - BOT_RAMP[0]))
            wbot = np.where(xs >= BOT_X, r, 1.0 if y <= RJ else 0.0)
        Wt[y] = wtop * wback * wbot
    Wt[~M] = 0.0

    # ---------------------------------------------------------------- new content (before blending)
    NEW = Ssrc.copy()
    rows_info = {}
    for y in range(R0, RJ + 1):
        xf = fs[y]
        fsi = int(np.floor(xf))
        bgS = float(np.median(LS[y, fsi - 22:fsi - 10]))
        seg = LS[y, fsi - 1:fsi + 5]
        xc = fsi - 1 + int(np.argmin(seg))
        Lc = float(LS[y, xc])
        Ccore = S[y, xc]
        # his-left background on this row and its own figure alpha
        fai = int(np.floor(fa[y]))
        bgA_rgb = np.median(A[y, fai - 22:fai - 10], 0)
        bgA = float(np.median(LA[y, fai - 22:fai - 10]))
        a_core = float(np.min(LA[y, fai - 1:fai + 5]))
        x0 = int(np.floor(T[y])) - FRONT_PAD
        for x in range(x0, xc):
            a = float(np.clip((bgS - LS[y, x]) / max(bgS - Lc, 1.0), 0.0, 1.0))
            aA = (bgA - LA[y, x]) / max(bgA - a_core, 1.0)
            dest = A[y, x] if aA <= 0.05 else bgA_rgb
            NEW[y, x] = a * Ccore + (1.0 - a) * dest
        rows_info[y] = {'xc': xc, 'Lcore': Lc, 'bgS': bgS, 'bgA': bgA}

    # ---------------------------------------------------------------- colour membrane (denim only)
    off = np.zeros((H, W, 3))
    mem_info = {}
    if args.membrane == 'on':
        dom = np.zeros((H, W), bool)
        for y in range(R0, R1 + 1):
            xs0 = int(np.floor(T[y])) + 3
            if y > RJ:
                xs0 = max(xs0, BOT_X)
            dom[y, xs0:int(np.floor(Bk[y])) + 1] = True
        # robust local differences (9x9 medians) on plain denim
        Am_ = np.stack([ndi.median_filter(A[..., c], size=9) for c in range(3)], -1)
        Sm_ = np.stack([ndi.median_filter(Ssrc[..., c], size=9) for c in range(3)], -1)
        gsel = (slice(1150, 1186), slice(686, 716))
        g = np.median(A[gsel].reshape(-1, 3), 0) - np.median(S[gsel].reshape(-1, 3), 0)
        mem_info['global_denim_diff_rgb_rows1150_1185_x686_715'] = g.tolist()
        bval = {}
        top_pts, back_pts = [], []
        for y in range(R0, R1 + 1):
            row = np.where(dom[y])[0]
            if len(row) == 0:
                continue
            xb = row[-1]
            if y == R0:
                for x in row:
                    top_pts.append((y, x))
            elif y == R1:
                for x in row:
                    bval[(y, x)] = g.copy()
            else:
                if y <= 1244:
                    back_pts.append((y, xb))
                else:
                    bval[(y, xb)] = g.copy()
            # front boundary: the outline (core colours match within about 1 level) -> 0
            bval[(y, row[0])] = np.zeros(3)
        # local values, clamped and smoothed along each boundary run
        for pts in (top_pts, back_pts):
            if not pts:
                continue
            v = np.array([Am_[y, x] - Sm_[y, x] for (y, x) in pts])
            v = np.clip(v, -MEMBRANE_MAX, MEMBRANE_MAX)
            v = ndi.gaussian_filter1d(v, 5.0, axis=0, mode='nearest')
            for (y, x), vv in zip(pts, v):
                if (y, x) not in bval:
                    bval[(y, x)] = vv
        sub = (slice(R0 - 1, R1 + 2), slice(600, 760))
        off_sub = solve_membrane(dom[sub], {(y - sub[0].start, x - sub[1].start): v for (y, x), v in bval.items()})
        off[sub] = off_sub
        off = np.clip(off, -MEMBRANE_MAX, MEMBRANE_MAX)
        mem_info['top_mean'] = np.mean([bval[p] for p in top_pts if p in bval], 0).tolist() if top_pts else None
        mem_info['back_upper_mean'] = np.mean([bval[p] for p in back_pts], 0).tolist() if back_pts else None
        mem_info['interior_mean'] = off[dom].mean(0).tolist()
        mem_info['interior_min_max'] = [float(off[dom].min()), float(off[dom].max())]
    # denim weight: 0 on the outline (core and 2 px behind), 1 from 4 px behind the front edge
    wden = np.zeros((H, W))
    for y in range(R0, R1 + 1):
        xs = np.arange(W)
        wden[y] = np.clip((xs - (T[y] + 2.0)) / 2.0, 0.0, 1.0)
        if y > RJ:
            wden[y][xs < BOT_X + 2] = 0.0
    NEW = NEW + off * wden[..., None]

    # ---------------------------------------------------------------- blend and write
    out = A * (1.0 - Wt[..., None]) + NEW * Wt[..., None]
    out8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    out8[~M] = A8[~M]
    Image.fromarray(out8).save(args.out, optimize=False)
    Image.fromarray((M * 255).astype(np.uint8)).save(args.mask_out)
    if args.weight_out:
        Image.fromarray(np.clip(Wt * 255, 0, 255).astype(np.uint8)).save(args.weight_out)
    if args.json:
        ys, xs = np.where(M)
        info = {'dx': -DX, 'dy': 0, 'rows': [R0, RJ, R1],
                'mask_px': int(M.sum()), 'mask_box_x0y0x1y1': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                'kshift_rows_1293_1302': kshift, 'membrane': mem_info,
                'target_edge_every5': {y: round(T[y], 2) for y in range(R0, R1 + 1, 5)},
                'front_core_rows_sample': {y: rows_info[y] for y in range(R0, RJ + 1, 10)}}
        json.dump(info, open(args.json, 'w'), indent=1, default=float)
    print('wrote', args.out, 'mask px', int(M.sum()))


if __name__ == '__main__':
    main()
