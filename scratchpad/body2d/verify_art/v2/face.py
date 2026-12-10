import json, sys, numpy as np
from PIL import Image
S = sys.argv[1]; V = sys.argv[2]
r = json.load(open(S + '/app/rig/rig.json')); F = r['layers']['face']; px0, py0 = r['plate_box'][:2]; mx0, my0 = r['mouth_box'][:2]
def ld(p): return np.asarray(Image.open(p).convert('RGBA'), dtype=np.float64) / 255
def over(dst, src, x=0, y=0, ga=1.0):
    h, w = src.shape[:2]
    d = dst[y:y+h, x:x+w]
    sa = src[..., 3:4] * ga; da = d[..., 3:4]
    oa = sa + da * (1 - sa)
    oc = np.where(oa > 0, (src[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-9), 0)
    dst[y:y+h, x:x+w] = np.concatenate([oc, oa], -1)
spr = {k: ld(S + '/app/rig/' + F[k]['sprite']) for k in F}
def face(expr, mouth=None, studs=True, free=True, ids=None):
    base = S + ('/app/rig/layers/face/' if free else '/app/rig/')
    c = np.zeros((288, 256, 4))
    over(c, ld(base + 'plates/%s.png' % expr))
    if mouth:
        over(c, ld(base + 'mouths/%s.png' % mouth), mx0 - px0, my0 - py0)
    if free and studs:
        for k in (ids or F):
            f = F[k]; pv = f['pivot']
            E = f['plates'].get(expr, f['plates']['neutral'])
            a = f['mouths'][mouth] if (mouth and f.get('mouths')) else E
            over(c, spr[k], int(np.floor(a[0] - pv[0] + 0.5)) - px0, int(np.floor(a[1] - pv[1] + 0.5)) - py0)
    return c
def to8(c):
    return np.round(np.concatenate([c[..., :3] * c[..., 3:4], c[..., 3:4]], -1) * 255).astype(np.int16)  # premultiplied for comparing
if __name__ == '__main__':
    exprs = list(F['p_septum']['plates'].keys())
    res = {}
    sheet = []
    for e in exprs:
        old = to8(face(e, free=False)); new = to8(face(e))
        d = np.abs(old - new).max(-1)
        res[e] = dict(max=int(d.max()), off2=int((d >= 2).sum()))
    for m in F['p_septum']['mouths']:
        old = to8(face('neutral', m, free=False)); new = to8(face('neutral', m))
        d = np.abs(old - new).max(-1)
        ys, xs = np.nonzero(d >= 2)
        res['neutral+' + m] = dict(max=int(d.max()), off2=int((d >= 2).sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
        Image.fromarray(np.concatenate([old, new], 1).clip(0, 255).astype(np.uint8)[150:260, :], 'RGBA').resize((1024, 220), Image.NEAREST).save(V + '/face_mouth_%s.png' % m)
    print(json.dumps(res, indent=0))
