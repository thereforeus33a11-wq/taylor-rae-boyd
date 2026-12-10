import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles14 as F
ANCH = dict(tan_lit=(226, 160, 135), tan_sh=(180, 111, 87), pale_lit=(241, 209, 178), pale_sh=(185, 150, 119))

def tan_level(img, mask):
    a = img[..., :3].astype(np.int64)
    key = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    u, inv = np.unique(key[mask], return_inverse=True)
    rgb = np.stack([(u >> 16) & 255, (u >> 8) & 255, u & 255], 1).astype(np.float64)
    y = np.log(np.maximum(rgb, 1))
    p0, ps = np.log(ANCH['pale_lit']), np.log(ANCH['pale_sh'])
    q0, qs = np.log(ANCH['tan_lit']), np.log(ANCH['tan_sh'])
    best = np.full(len(u), np.inf); be = np.zeros(len(u)); bt = np.zeros(len(u))
    for t in np.arange(-1.2, 2.21, 0.04):
        A = p0 + t * (ps - p0)
        Bv = (q0 - p0) + t * ((qs - q0) - (ps - p0))
        e = ((y - A) @ Bv) / (Bv @ Bv)
        r = y - A[None] - e[:, None] * Bv[None]
        err = (r * r).sum(1)
        better = err < best
        best[better] = err[better]; be[better] = e[better]; bt[better] = t
    E = np.zeros(mask.shape, np.float32); T = np.zeros(mask.shape, np.float32); R = np.zeros(mask.shape, np.float32)
    E[mask] = be[inv]; T[mask] = bt[inv]; R[mask] = np.sqrt(best[inv])
    return E, T, R

if __name__ == '__main__':
    import time
    for nm, p in [('back', 'fix14/back/work/bare_clean.png'), ('front', 'fix14/front/repose/fr/bare_clean_v14a.png'), ('herright', 'fix14/herright/bare_clean_v14a.png')]:
        b = F.load_rgb('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/' + p)
        sk = F.skin_mask(b)
        t0 = time.time(); E, T, R = tan_level(b, sk); print(nm, time.time() - t0)
        print(' e pct', np.percentile(E[sk], [1, 5, 25, 50, 75, 95, 99]).round(2), 'resid med', np.median(R[sk]).round(3), np.percentile(R[sk], 95).round(3))
        h = np.histogram(E[sk], bins=np.arange(-0.4, 1.6, 0.1))[0]
        print(' hist', (h / 1000).astype(int))
        vis = np.zeros(b.shape, np.uint8); vis[...] = 40
        col = cv2.applyColorMap(np.clip(E * 200 + 20, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1]
        vis[sk] = col[sk]
        cv2.imwrite('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/proto/e_%s.png' % nm, cv2.resize(vis, None, fx=0.3, fy=0.3, interpolation=cv2.INTER_AREA)[..., ::-1])
