"""face_septum.py: the skin under the septum ring on every stud-free face plate and viseme (plates_fix), redrawn as
his own nose underside in place of the flat refill that left a keyhole (and, on the grin and laugh plates, a pink disc).

- The ring sits on the same pixels in every plate (its per-plate anchors are within 0.1 px of the neutral one), so the
  domain in every picture is the sprite's own pixels at its neutral place, grown 1 px, plus ring-edge pixels next to
  it (septum_fill.grow). Pixels the old refill changed outside that domain go back to his original picture.
- The nose shape is taken once, on the neutral plate (septum_fill.shape), and used for every picture; the colours are
  fitted on each picture's own pixels (on a viseme: the viseme drawn over the new neutral plate).
- The septum sprite's soft edge is solved again over the new neutral plate, so the neutral plate with the sprite at its
  neutral place is his original neutral plate (exact_alpha, within 0.5 per channel).
usage: python3 face_septum.py --orig ../app/rig --fixed ../plates_fix --out ../under/face"""
import argparse, json, os, hashlib
import numpy as np, cv2
from PIL import Image
import septum_fill as sf, under_fill as uf, edit_in_mask as em

ap = argparse.ArgumentParser()
ap.add_argument('--orig', required=True); ap.add_argument('--fixed', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
anc = json.load(open(os.path.join(a.fixed, 'anchors.json')))
sp = anc['sprites']['p_septum']
spr = np.asarray(Image.open(os.path.join(a.fixed, sp['sprite'])).convert('RGBA')).copy()
sox, soy = sp['neutral_origin']
PLATE = (720, 224); MOUTH = (779, 423)
ZONE = (811, 412, 868, 451)
FW, FH = 1664, 2496
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
# working window in frame coords
WX0, WY0, WX1, WY1 = 795, 400, 885, 470


def load(kind, root, f):
    return np.asarray(Image.open(os.path.join(root, kind, f)).convert('RGBA'))


def to_frame(pic, ox, oy, base=None):
    """the picture placed in the working window (over `base` when given)"""
    out = np.zeros((WY1 - WY0, WX1 - WX0, 4)) if base is None else base.copy()
    h, w = pic.shape[:2]
    for y in range(WY0, WY1):
        py = y - oy
        if not 0 <= py < h:
            continue
        for x0 in (WX0,):
            px0, px1 = max(0, WX0 - ox), min(w, WX1 - ox)
            if px1 <= px0:
                continue
            src = pic[py, px0:px1].astype(np.float64)
            dst = out[y - WY0, px0 + ox - WX0:px1 + ox - WX0]
            al = src[:, 3:] / 255.0
            dst[:, :3] = dst[:, :3] * (1 - al) + src[:, :3] * al
            dst[:, 3:] = np.maximum(dst[:, 3:], src[:, 3:])
    return out


# sprite cover at its neutral place, grown 1 px (window coords)
cover = np.zeros((WY1 - WY0, WX1 - WX0), bool)
ys, xs = np.nonzero(spr[..., 3] > 0)
cover[ys + soy - WY0, xs + sox - WX0] = True
cover1 = cv2.dilate(cover.astype(np.uint8), sf.K(1)) > 0

# the nose shape, once, from the neutral plate (stud-free)
neu_fixed = load('plates', a.fixed, 'neutral.png')
nf_win = to_frame(neu_fixed, *PLATE)
Dn = cover1 & (nf_win[..., 3] > 0)
Wn, Dn2, shp = sf.shape(nf_win[..., :3], Dn)
Dn2 &= cv2.dilate(cover.astype(np.uint8), sf.K(2)) > 0
rep = {'shape': shp}
new_neutral = None
for kind, (ox, oy) in (('plates', PLATE), ('mouths', MOUTH)):
    os.makedirs(os.path.join(a.out, kind), exist_ok=True)
    names = sorted(os.listdir(os.path.join(a.fixed, kind)))
    if kind == 'plates':
        names = ['neutral.png'] + [n for n in names if n != 'neutral.png']
    for f in names:
        fixed = load(kind, a.fixed, f)
        orig = load(kind, a.orig, f)
        out = fixed.copy()
        h, w = out.shape[:2]
        # pixels the old refill changed outside the ring's domain: back to his original picture
        diff = np.abs(orig[..., :3].astype(int) - fixed[..., :3].astype(int)).max(2) > 0
        n, lab, st, cen = cv2.connectedComponentsWithStats(diff.astype(np.uint8), connectivity=8)
        zone = np.zeros_like(diff)
        for k in range(1, n):
            cx, cy = cen[k][0] + ox, cen[k][1] + oy
            if ZONE[0] <= cx <= ZONE[2] and ZONE[1] <= cy <= ZONE[3]:
                zone |= lab == k
        Dpic = np.zeros((h, w), bool)
        yy, xx = np.nonzero(Dn2)
        py, px = yy + WY0 - oy, xx + WX0 - ox
        ok = (py >= 0) & (py < h) & (px >= 0) & (px < w)
        Dpic[py[ok], px[ok]] = True
        Dpic &= fixed[..., 3] > 0
        # pixels the ring does not cover (sprite alpha 0) that his picture shows as skin or nose are his own and stay
        sa_pic = np.full((h, w), -1)
        sy, sx = np.mgrid[0:spr.shape[0], 0:spr.shape[1]]
        qy, qx = sy + soy - oy, sx + sox - ox
        k3 = (qy >= 0) & (qy < h) & (qx >= 0) & (qx < w)
        sa_pic[qy[k3], qx[k3]] = spr[..., 3][k3]
        oo = orig[..., :3].astype(np.float64)
        skinlike = ((oo[..., 0] - oo[..., 2]) >= 32) & (oo[..., 0] >= 180)
        own = (sa_pic <= 0) & skinlike
        n_own = int((Dpic & own).sum())
        Dpic &= ~own
        restore = zone & ~Dpic
        out[restore, :3] = orig[restore, :3]
        r = dict(domain_px=int(Dpic.sum()), restored_px=int(restore.sum()), own_px_kept=n_own,
                 domain_outside_sprite_px=int((Dpic & (sa_pic < 0)).sum()), domain_alpha0_px=int((Dpic & (sa_pic == 0)).sum()))
        if Dpic.any():
            base = None if kind == 'plates' else to_frame(new_neutral, *PLATE)
            win = to_frame(out, ox, oy, base)
            Dw = np.zeros_like(Dn2)
            Dw[py[ok] + oy - WY0, px[ok] + ox - WX0] = Dpic[py[ok], px[ok]]
            # his upper lip (below the ring on the open-mouth plates): pixels his own picture shows as lip stay his;
            # they are not part of the domain, and the lip grown 1 px is left out of the skin fit
            o_pic = orig[..., :3].astype(np.float64)
            Yf = np.arange(h)[:, None] + oy + np.zeros((1, w))
            lip_pic = (Yf >= 443) & ((o_pic[..., 0] - o_pic[..., 2]) > 52) & (o_pic[..., 0] > 150) & (orig[..., 3] > 0)
            lip = np.zeros_like(Dw)
            ly, lx = np.nonzero(lip_pic)
            wy, wx = ly + oy - WY0, lx + ox - WX0
            k2 = (wy >= 0) & (wy < Dw.shape[0]) & (wx >= 0) & (wx < Dw.shape[1])
            lip[wy[k2], wx[k2]] = True
            Dw &= ~lip
            rgbw = win[..., :3]
            filled, field, st2 = sf.fill(rgbw, Dw, Wn, exclude=cv2.dilate(lip.astype(np.uint8), sf.K(1)) > 0)
            # seams: the fit's own gradients inside, his own pixels at the border (where they are within 12 levels of
            # the fit there; freckles, lip and ring remnants are left out of the border)
            ones = np.ones(Dw.shape)
            filled, nb = em.seam_poisson(filled, ones, Dw, rgbw, ones, np.array([-999.0] * 3), field)
            r.update(st2, seam_border_px=nb, lip_px=int(lip.sum()))
            Dpic[py[ok], px[ok]] &= Dw[py[ok] + oy - WY0, px[ok] + ox - WX0]
            pa = out[py[ok], px[ok], 3].astype(np.float64) / 255.0
            C = filled[py[ok] + oy - WY0, px[ok] + ox - WX0]
            if base is None:
                F = C
            else:   # the viseme's own colour so that viseme over plate gives the filled value
                B = base[py[ok] + oy - WY0, px[ok] + ox - WX0, :3]
                F = np.where(pa[:, None] > 0, (C - (1 - pa[:, None]) * B) / np.maximum(pa[:, None], 1e-6), C)
            sel = Dpic[py[ok], px[ok]]
            out[py[ok][sel], px[ok][sel], :3] = np.clip(np.round(F[sel]), 0, 255).astype(np.uint8)
            # what the old refill changed and the new domain does not cover (his lip's top edge): his original pixels
            o = orig[..., :3].astype(np.float64)
            zbox = np.zeros((h, w), bool)
            zbox[max(0, ZONE[1] - oy - 4):max(0, ZONE[3] - oy + 5), max(0, ZONE[0] - ox - 4):max(0, ZONE[2] - ox + 5)] = True
            back = (zone | (np.abs(out[..., :3].astype(int) - orig[..., :3].astype(int)).max(2) > 0)) & ~Dpic & zbox
            # under the ring's own pixels only his lip and skin come back (his ring's metal never does)
            cov_pic = np.zeros((h, w), bool)
            cov_pic[py[ok], px[ok]] = cover1[py[ok] + oy - WY0, px[ok] + ox - WX0]
            skin_pic = ((o[..., 0] - o[..., 2]) >= 32) & (o[..., 0] >= 205) & ~lip_pic
            back &= ~cov_pic | lip_pic | skin_pic | own
            out[back, :3] = orig[back, :3]
            left = cov_pic & ~Dpic & ~lip_pic & ~skin_pic & (out[..., 3] > 0)
            # any ring pixel still left (outside the fill and not lip in his picture): the mean of its filled or lip
            # neighbours
            for _ in range(3):
                if not left.any():
                    break
                good = ~left & (out[..., 3] > 0)
                acc = np.zeros((h, w, 3)); cnt = np.zeros((h, w))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dy == dx == 0:
                            continue
                        g = np.roll(np.roll(good, dy, 0), dx, 1)
                        v = np.roll(np.roll(out[..., :3].astype(np.float64), dy, 0), dx, 1)
                        acc += v * g[..., None]; cnt += g
                fillp = left & (cnt > 0)
                out[fillp, :3] = np.round(acc[fillp] / cnt[fillp, None]).astype(np.uint8)
                left &= ~fillp
            # the ring's light rim where it lies outside the sprite (his cel outline of the metal) goes with the ring:
            # pixels next to the metal, above his lip, lighter than the median of the 3x3 skin around them by more than 10
            metal = cv2.dilate((sa_pic == 255).astype(np.uint8), sf.K(2)) > 0
            Yp = np.arange(h)[:, None] + oy + np.zeros((1, w))
            cand = metal & (sa_pic < 255) & (Yp < 444) & ~lip_pic & (out[..., 3] > 0)
            rim = np.zeros((h, w), bool)
            for _ in range(2):
                lum = out[..., :3].astype(np.float64).mean(2)
                ys_, xs_ = np.nonzero(cand & ~rim)
                for y_, x_ in zip(ys_, xs_):
                    y0_, y1_, x0_, x1_ = max(0, y_ - 1), y_ + 2, max(0, x_ - 1), x_ + 2
                    ok_ = ~(rim[y0_:y1_, x0_:x1_] | lip_pic[y0_:y1_, x0_:x1_]) & (out[y0_:y1_, x0_:x1_, 3] > 0)
                    ok_[y_ - y0_, x_ - x0_] = False
                    if ok_.sum() < 3:
                        continue
                    med = np.median(out[y0_:y1_, x0_:x1_, :3][ok_].astype(np.float64), axis=0)
                    if lum[y_, x_] - med.mean() > 10:
                        out[y_, x_, :3] = np.round(med).astype(np.uint8); rim[y_, x_] = True
            r['ring_rim_px'] = int(rim.sum())
            r['ring_px_lip_restored'] = int((back & cov_pic).sum())
            r['lip_kept_px'] = int((lip_pic & cov_pic).sum())
            r['ring_px_left'] = int(left.sum())
            r['restored_after_px'] = int(back.sum())
        assert (out[..., 3] == fixed[..., 3]).all()
        p = os.path.join(a.out, kind, f)
        Image.fromarray(out, 'RGBA').save(p, optimize=True)
        r['md5'] = md5(p)
        rep['%s/%s' % (kind, f)] = r
        if kind == 'plates' and f == 'neutral.png':
            new_neutral = out.copy()

# the sprite's soft edge over the new neutral plate: neutral plate + sprite = his original neutral plate
newn = new_neutral.astype(np.float64)
orign = load('plates', a.orig, 'neutral.png').astype(np.float64)
h, w = spr.shape[:2]
x0, y0 = sox - PLATE[0], soy - PLATE[1]
P = orign[y0:y0 + h, x0:x0 + w, :3]; R = newn[y0:y0 + h, x0:x0 + w, :3]
soft = (spr[..., 3] > 0) & (spr[..., 3] < 255)
# ring traces under alpha 0 that the new plate no longer carries: the smallest alpha that gives his original back
pad = (spr[..., 3] == 0) & (np.abs(P - R).max(2) > 0.5)
spr2 = spr.copy()
for m, a0 in ((soft, spr[..., 3] / 255.0), (pad, np.full(spr.shape[:2], 1 / 255.0))):
    if m.any():
        k, F = uf.exact_alpha(P[m], R[m], a0[m])
        spr2[m, 3] = k; spr2[m, :3] = F
os.makedirs(os.path.join(a.out, 'sprites'), exist_ok=True)
ps = os.path.join(a.out, 'sprites', 'p_septum.png')
Image.fromarray(spr2, 'RGBA').save(ps, optimize=True)
al = spr2[..., 3:4] / 255.0
comp = newn[y0:y0 + h, x0:x0 + w, :3] * (1 - al) + spr2[..., :3] * al
full = newn[..., :3].copy(); full[y0:y0 + h, x0:x0 + w] = comp
d = np.abs(np.round(full) - orign[..., :3])
# measured in the septum's own zone (the other three pieces' refills sit elsewhere on this plate)
zm = np.zeros(orign.shape[:2], bool)
zm[ZONE[1] - PLATE[1] - 4:ZONE[3] - PLATE[1] + 4, ZONE[0] - PLATE[0] - 4:ZONE[2] - PLATE[0] + 4] = True
zm &= orign[..., 3] > 0
rep['sprite'] = dict(md5=md5(ps), soft_px=int(soft.sum()), padded_px=int(pad.sum()), alpha_changed_px=int((spr2[..., 3] != spr[..., 3]).sum()),
                     neutral_with_sprite_vs_original=dict(max=int(d[zm].max()), px_over_1=int((d.max(2)[zm] > 1).sum())))
json.dump(rep, open(os.path.join(a.out, 'septum.json'), 'w'), indent=1)
print(json.dumps(rep['sprite']), json.dumps(rep['shape']))
print({k_: (v.get('domain_px'), v.get('restored_px'), v.get('nose_fit_px'), v.get('skin_fit_px')) for k_, v in rep.items() if k_ not in ('sprite', 'shape')})
