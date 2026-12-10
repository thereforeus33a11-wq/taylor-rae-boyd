import json, sys, hashlib
import numpy as np
from PIL import Image
S = sys.argv[1]; V = sys.argv[2]
rig = json.load(open(S + '/app/rig/rig.json')); L = rig['layers']
atl = []
for a in L['atlases']:
    p = S + '/app/rig/' + a['file']
    assert hashlib.md5(open(p,'rb').read()).hexdigest() == a['md5'], p
    atl.append(np.asarray(Image.open(p).convert('RGBA'), dtype=np.uint8))
W, H = L['frame']; T = L['tile']
def part(n):
    e = L['parts'][n]; out = np.zeros((H, W, 4), np.uint8)
    for a, ax, ay, fx, fy in e.get('tiles') or []:
        tw, th = min(T, W - fx), min(T, H - fy)
        out[fy:fy+th, fx:fx+tw] = atl[a][ay:ay+th, ax:ax+tw]
    if e.get('md5'):
        ok = hashlib.md5(out.tobytes()).hexdigest() == e['md5']
        if not ok: print('PART MD5 MISMATCH', n)
    return out
def compose(names, mode='float'):
    bg = np.array(L['bg'], np.float64)
    if mode == 'float':
        c = np.ones((H, W, 3)) * bg
        for n in names:
            p = part(n).astype(np.float64); a = p[..., 3:4] / 255
            c = c * (1 - a) + p[..., :3] * a
        return np.clip(np.round(c), 0, 255).astype(np.uint8)
    else:
        c = np.ones((H, W, 3), np.float64) * bg
        for n in names:
            p = part(n).astype(np.float64); a = p[..., 3:4] / 255
            c = np.round(c * (1 - a) + p[..., :3] * a)
        return c.astype(np.uint8)
if __name__ == '__main__':
    ds = json.load(open(V + '/ds_out.json'))
    names = ds['dressed']['parts']
    ref = np.asarray(Image.open('/home/user/kyoko-agent/taylor/live/rig/body.jpg').convert('RGB'), dtype=np.int16)
    print('ref', ref.shape)
    res = {}
    for mode in ('float', 'step8'):
        c = compose(names, mode)
        d = np.abs(c.astype(np.int16) - ref).max(-1)
        res[mode] = dict(max=int(d.max()), off1=int((d == 1).sum()), off2=int((d >= 2).sum()), total=int(d.size))
        if mode == 'float':
            Image.fromarray(c).save(V + '/dressed_float.png')
            ys, xs = np.nonzero(d >= 2)
            if len(xs): print('off2 bbox', xs.min(), ys.min(), xs.max(), ys.max())
    print(json.dumps(res))
    # coverage: every pixel of body.jpg that isn't bg covered by alpha 255 cumulatively?
    cov = np.zeros((H, W)); 
    for n in names: cov = np.maximum(cov, part(n)[..., 3])
    # pixels with total alpha (1-prod(1-a)) < 1
    T1 = np.ones((H, W))
    for n in names: T1 *= (1 - part(n)[..., 3] / 255)
    nonbg = np.abs(ref - np.array(L['bg'])).max(-1) > 3
    print('nonbg px', int(nonbg.sum()), 'nonbg with transmittance>0.01', int(((T1 > 0.01) & nonbg).sum()))
