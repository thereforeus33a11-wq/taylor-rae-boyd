import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/proto')
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles14 as F
from emap import tan_level
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
views = dict(front=('fix14/front/repose/fr/clothed_clean_v14a.png', 'fix14/front/repose/fr/bare_clean_v14a.png', 820),
             back=('fix14/back/work/clothed_clean.png', 'fix14/back/work/bare_clean.png', 820),
             herright=('fix14/herright/clothed_clean_v14a.png', 'fix14/herright/bare_clean_v14a.png', 820))
out = []
for nm, (pc, pb, split) in views.items():
    c = F.load_rgb(S + pc); b = F.load_rgb(S + pb)
    skb = F.fill_small_holes(F.skin_mask(b), 60, b) & ~F.hair_mask(b, 0)
    skc = F.skin_mask(c)
    same = np.abs(c.astype(int) - b.astype(int)).max(-1) <= 2
    occ = skb & ~skc & ~same
    a = c.astype(np.float32); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = 0.299 * R + 0.587 * G + 0.114 * B
    mx, mn = a.max(-1), a.min(-1)
    H, W = L.shape
    yy = np.mgrid[0:H, 0:W][0]
    blue = (B > R + 8) & (L < 200)
    white = (mx - mn < 34) & (L >= 150) & ~blue
    red = (R > G + 50) & (R > B + 40)
    cls = np.zeros((H, W), np.uint8)   # 0 unknown, 1 tee, 2 denim, 3 other
    cls[occ & blue] = 2
    cls[occ & white & (yy < split)] = 1
    cls[occ & white & (yy >= split)] = 2
    cls[occ & red & (yy < split)] = 1
    cls[occ & red & (yy >= split)] = 3
    known = cls > 0
    unk = occ & ~known
    if known.any():
        _, (iy, ix) = ndi.distance_transform_edt(~known, return_indices=True)
        cls[unk] = cls[iy[unk], ix[unk]]
    print(nm, 'occ', occ.sum(), 'tee', (cls == 1).sum(), 'denim', (cls == 2).sum(), 'other', (cls == 3).sum())
    E, T, Rr = tan_level(b, skb)
    nontan = skb & (E < 0.6)
    dist, (iy, ix) = ndi.distance_transform_edt(cls == 0, return_indices=True)
    cov = np.zeros((H, W), np.uint8)
    cov[nontan] = cls[iy[nontan], ix[nontan]]
    cov[nontan & (dist > 45)] = 4   # isolated non-tan (band-aid, palms visible in both)
    vis = (b * 0.35).astype(np.uint8)
    colors = {1: (80, 200, 255), 2: (40, 60, 220), 3: (220, 60, 220), 4: (255, 255, 0)}
    tanm = skb & (E >= 0.6)
    vis[tanm] = (200, 110, 70)
    for k, col in colors.items():
        vis[cov == k] = col
    out.append(cv2.resize(vis, None, fx=0.3, fy=0.3, interpolation=cv2.INTER_AREA))
hh = max(o.shape[0] for o in out)
cv2.imwrite(S + 'fix15/freckles/work15/proto/cov_all.png', np.concatenate([np.pad(o, ((0, hh - o.shape[0]), (0, 0), (0, 0))) for o in out], 1)[..., ::-1])
