import sys, numpy as np
from PIL import Image
def mask(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(int)
    a = a[6:-6, 6:-6]
    border = np.concatenate([a[:8].reshape(-1,3), a[-8:].reshape(-1,3), a[:, :8].reshape(-1,3), a[:, -8:].reshape(-1,3)])
    bg = np.median(border, axis=0); m = np.abs(a-bg).sum(2) > 45
    rows = np.where(m.sum(1) > 3)[0]; return m, rows[0], rows[-1]
for p in sys.argv[1:]:
    m, t, b = mask(p); H = b - t
    # body center from boots region (0.9-0.98)
    cols = np.where(m[int(t+0.93*H)])[0]; cx = (cols.min()+cols.max())/2
    res = []
    for f in np.arange(0.20, 0.80, 0.025):
        y = int(t + f*H); row = m[y]
        # walk out from cx-ish: find extent of segments whose start lies within cx +- 0.115H
        segs=[]; s=None
        for x in range(len(row)):
            if row[x] and s is None: s=x
            if (not row[x]) and s is not None: segs.append((s,x)); s=None
        if s is not None: segs.append((s,len(row)))
        segs=[(a,c) for a,c in segs if c-a>3 and abs((a+c)/2-cx) < 0.12*H]
        if segs: L=min(a for a,c in segs); R=max(c for a,c in segs); res.append('%.3f:%.3f' % (f, (R-L)/H))
    print(p.split('/')[-1]); print('  ' + '  '.join(res))
