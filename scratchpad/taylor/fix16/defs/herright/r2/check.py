"""r2 checks: per-line beading (darkest pixel per column/row along the line, detrended modulation), depth, the
shade hard-edge scan, and the bare/clothed shared-skin consistency. Usage: check.py [prefix_dir]"""
import sys, json, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herright'
O = sys.argv[1] if len(sys.argv) > 1 else H + '/r2/out'


def beading(img, pts, curve='spline', frac=(0.25, 0.75), rad=3):
    C, s = dl.curve_points(dict(points=pts, curve=curve))
    L = dl.luma(img.astype(float))
    a, b = frac[0] * s[-1], frac[1] * s[-1]
    sel = C[(s >= a) & (s <= b)]
    d = np.abs(np.diff(C[:, 0])).sum() > np.abs(np.diff(C[:, 1])).sum()  # more horizontal -> per column
    vals = []
    keys = np.unique(np.rint(sel[:, 0 if d else 1]).astype(int))
    for k in keys:
        q = sel[np.rint(sel[:, 0 if d else 1]).astype(int) == k]
        c = q[:, 1 if d else 0].mean()
        lo, hi = int(np.floor(c - rad)), int(np.ceil(c + rad))
        seg = L[lo:hi + 1, k] if d else L[k, lo:hi + 1]
        ref = max(np.median(L[lo - 6:lo - 3, k]) if d else np.median(L[k, lo - 6:lo - 3]),
                  np.median(L[hi + 3:hi + 6, k]) if d else np.median(L[k, hi + 3:hi + 6]))
        vals.append((k, ref - seg.min(), seg.min()))
    v = np.array([x[1] for x in vals])
    if len(v) < 5:
        return dict(n=len(v))
    tr = ndi.uniform_filter1d(v, 9, mode='nearest')
    r = v / np.maximum(tr, 1e-6)
    return dict(n=len(v), depth_med=round(float(np.median(v)), 1), mod_std=round(float(np.std(r)), 3),
                mod_maxdev=round(float(np.abs(r - 1).max()), 3), mins=[int(x[2]) for x in vals])


def main():
    out = {}
    v14 = {k: dl.load_rgb(f'{T}/fix14/herright/{k}_v14.png') for k in ['bare', 'clothed']}
    comp = {k: dl.load_rgb(f'{O}/{k}_defs_composite.png') for k in ['bare', 'clothed']}
    print('--- v14 reference lines (bare)')
    for nm, pts in [('v14 serratus', [[868, 691], [886, 712], [905, 734]]),
                    ('v14 oblique', [[934, 872], [940, 920], [948, 980], [956, 1040], [957, 1060]]),
                    ('v14 elbow', [[734, 785], [736, 800], [738, 817]])]:
        r = beading(v14['bare'], pts, 'polyline' if 'serr' in nm else 'spline')
        print(f'  {nm:28s} {dict((k, r[k]) for k in r if k != "mins")}')
    try:
        r1 = dl.load_rgb(f'{H}/archive_r1/bare_v16defs.png')
    except Exception:
        r1 = None
    for kind in ['bare', 'clothed']:
        d = json.load(open(f'{H}/{kind}_strokes.json'))
        print(f'--- {kind} new lines')
        for it in d['items']:
            if it['type'] != 'line':
                continue
            r = beading(comp[kind], it['points'], it.get('curve', 'spline'))
            if r.get('n', 0) < 5:
                print(f'  {it["name"]:28s} (clipped / too short here)')
                continue
            out[f'{kind}:{it["name"]}'] = r
            print(f'  {it["name"]:28s} n {r["n"]:3d} depth {r["depth_med"]:5.1f} mod {r["mod_std"]:.3f} maxdev {r["mod_maxdev"]:.3f}')
        # fold tail
        r = beading(comp[kind], [[712, 1296.0], [716.0, 1295.3], [722.0, 1293.9], [725, 1293.1]], 'spline', frac=(0, 1), rad=2)
        print(f'  fold tail x712-725            mins {r.get("mins")} mod {r.get("mod_std")}')
    # hard-edge scan for shades: an unshaded skin-coloured pixel 4-adjacent to a pixel shaded >= 4 luma darker
    print('--- shade hard-edge scan')
    for kind in ['bare', 'clothed']:
        b = v14[kind].astype(float); c = comp[kind].astype(float)
        Lb, Lc = dl.luma(b), dl.luma(c)
        dL = Lb - Lc
        mul = dl.load_rgb(f'{O}/{kind}_defs_shade_mul.png').astype(float)
        shaded = (mul < 254.5).any(-1)
        ink = np.array(__import__('PIL.Image', fromlist=['Image']).open(f'{O}/{kind}_defs_ink.png'))[..., 3] > 0
        rb = b[..., 0] - b[..., 2]
        skinlike = (rb > 30) & (Lb > 90)
        un = (dL < 0.5) & skinlike & ~ink
        bad = np.zeros_like(un)
        for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nb = np.roll(np.roll(dL, dy, 0), dx, 1)
            nbs = np.roll(np.roll(shaded & ~ink, dy, 0), dx, 1)
            nbL = np.roll(np.roll(Lc, dy, 0), dx, 1)
            bad |= un & nbs & (nb >= 4) & (Lc - nbL >= 4)
        ys, xs = np.nonzero(bad)
        print(f'  {kind}: {len(ys)} px', list(zip(xs[:12].tolist(), ys[:12].tolist())))
    # shared-skin consistency
    sh = np.all(v14['bare'] == v14['clothed'], axis=2)
    chb = np.any(comp['bare'] != v14['bare'], 2); chc = np.any(comp['clothed'] != v14['clothed'], 2)
    only = sh & (chb ^ chc); dif = sh & np.any(comp['bare'] != comp['clothed'], 2)
    md = np.abs(comp['bare'].astype(int) - comp['clothed'].astype(int)).max(2)[dif]
    ys, xs = np.nonzero(dif)
    print(f'--- shared px {int(sh.sum())}: changed in only one image {int(only.sum())}, composites differ {int(dif.sum())} '
          f'(max channel diff {int(md.max()) if md.size else 0}; bbox {xs.min() if len(xs) else None}-{xs.max() if len(xs) else None} x {ys.min() if len(ys) else None}-{ys.max() if len(ys) else None})')
    if len(ys):
        fmc = dl.figure_masks(v14['clothed'])
        dist = ndi.distance_transform_edt(fmc['skin'] | ~sh)
        nonskin_c = ~fmc['skin']
        dd = ndi.distance_transform_edt(~nonskin_c)
        print('    distance of differing px to clothed non-skin: max', float(dd[dif].max()), 'median', float(np.median(dd[dif])))
    json.dump(out, open(f'{O}/check_beading.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
