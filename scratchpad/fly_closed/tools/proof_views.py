"""Pixel proof for the four closed-fly views. python3 -I proof_views.py <scratchpad>  -> check/views.json"""
import sys, json, hashlib
import numpy as np
from PIL import Image
S = sys.argv[1]
sys.path.insert(0, f'{S}/chest_swell/sheet/tools')
from measure2 import figure
L = lambda p: np.asarray(Image.open(p).convert('RGB'))
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
def bbox(m):
    ys, xs = np.nonzero(m); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if m.any() else None
rep = {}
for v in ['front', 'hisleft', 'hisright', 'back']:
    a, b = f'{S}/chest_swell/final/clothed_{v}.png', f'{S}/fly_closed/final/clothed_{v}.png'
    A, B = L(a), L(b)
    d = (A != B).any(2)
    r = dict(size=list(Image.open(b).size), mode=Image.open(b).mode, md5_soft=md5(a), md5_new=md5(b),
             changed_px=int(d.sum()), box=bbox(d), max_level=int(np.abs(A.astype(int) - B.astype(int)).max()))
    if v == 'front':
        M = np.asarray(Image.open(f'{S}/rig_him/body/work/fly_region.png')) > 0
    elif v in ('hisleft', 'hisright'):
        M = np.asarray(Image.open(f'{S}/fly_closed/check/fly_region_{v}.png')) > 0
    else:
        M = np.zeros(d.shape, bool)
    r.update(mask_px=int(M.sum()), mask_box=bbox(M), changed_outside_mask=int((d & ~M).sum()))
    # what the region held before and after (skin = bare-skin colour test; bright = zipper teeth / slider glints)
    for tag, X in (('before', A), ('after', B)):
        x = X.astype(int); R_, G_, B_ = x[..., 0], x[..., 1], x[..., 2]
        Y = 0.3 * R_ + 0.59 * G_ + 0.11 * B_
        skin = (R_ - G_ >= 24) & (G_ >= 0.45 * R_) & (Y >= 70) & (R_ - B_ >= 25)
        bright_neutral = (Y >= 150) & (np.abs(R_ - B_) < 25) & (np.abs(R_ - G_) < 25)
        r[f'skin_px_in_mask_{tag}'] = int((skin & M).sum())
        # skin inside the mask that is NOT part of the belly skin continuing from outside the mask (i.e. skin that
        # would show through the jeans): connected components of the skin test lying wholly inside the mask
        import cv2
        n, lab = cv2.connectedComponents(skin.astype(np.uint8), connectivity=8)
        out_lab = np.unique(lab[skin & ~M])
        iso = skin & M & ~np.isin(lab, out_lab)
        r[f'isolated_skin_px_in_mask_{tag}'] = int(iso.sum())
        _, _, figm, *_ = figure(b if tag == 'after' else a)
        r[f'zipper_like_px_in_mask_{tag}'] = int((bright_neutral & M & figm).sum())
    rep[v] = r
# side views: figure pixels in front of the new jeans line (the old folded-out lapel), before/after
for v, sign in (('hisleft', -1), ('hisright', 1)):
    for tag, p in (('before', f'{S}/chest_swell/final/clothed_{v}.png'), ('after', f'{S}/fly_closed/final/clothed_{v}.png')):
        _, _, fig, *_ = figure(p)
        rows = range(1110, 1210)
        edge = [int(np.nonzero(fig[y, 560:800])[0].min() + 560) if sign < 0 else int(np.nonzero(fig[y, 880:1100])[0].max() + 880) for y in rows]
        rep[v][f'front_edge_x_y1110_1209_{tag}'] = [min(edge), max(edge)]
        rep[v][f'front_edge_max_row_step_{tag}'] = int(np.abs(np.diff(edge)).max())
# back: hip silhouette smoothness (no flap can show from behind)
_, _, fig, *_ = figure(f'{S}/fly_closed/final/clothed_back.png')
le = [int(np.nonzero(fig[y, 540:840])[0].min() + 540) for y in range(1000, 1300)]
re_ = [int(np.nonzero(fig[y, 840:1140])[0].max() + 840) for y in range(1000, 1300)]
rep['back']['hip_edge_x_ranges_y1000_1299'] = [[min(le), max(le)], [min(re_), max(re_)]]
rep['back']['hip_edges_max_row_step'] = [int(np.abs(np.diff(le)).max()), int(np.abs(np.diff(re_)).max())]
rep['back']['identical_to_soft_back'] = md5(f'{S}/chest_swell/final/clothed_back.png') == md5(f'{S}/fly_closed/final/clothed_back.png')
rep['back']['identical_to_canon_back'] = md5(f'{S}/venice_help/turnaround/final/clothed_back.png') == md5(f'{S}/fly_closed/final/clothed_back.png')
json.dump(rep, open(f'{S}/fly_closed/check/views.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
