"""Measure every level against the flat canon (and the old bust for reference). Writes levels/measure.json."""
import numpy as np, cv2, json, hashlib
from PIL import Image
from scipy import ndimage as ndi
import meas_side as MS, meas_front as MF

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CAN = S + '/venice_help/turnaround/final/'
OLD = S + '/venice_help/turnaround/final_bust_pre8dec/'
L = S + '/chest_swell/levels/'
def load(p):
    im = Image.open(p); return im.size, im.mode, np.asarray(im.convert('RGB'))
def sha(a): return hashlib.sha1(np.ascontiguousarray(a).tobytes()).hexdigest()[:12]
def lum(a): return a.astype(float) @ [0.299, 0.587, 0.114]

def diffinfo(a, b):
    d = np.abs(a.astype(int) - b.astype(int)).max(-1)
    out = {}
    for name, m in (('any', d > 0), ('gt8', d > 8)):
        ys, xs = np.nonzero(m)
        out[name] = dict(n=int(m.sum()), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
    bx = out['any']['box']
    if bx:
        ma = a.copy(); mb = b.copy()
        ma[bx[1]:bx[3] + 1, bx[0]:bx[2] + 1] = 0; mb[bx[1]:bx[3] + 1, bx[0]:bx[2] + 1] = 0
        out['outside_box_identical'] = bool(np.array_equal(ma, mb))
    return out

CROPS = {
 'front': {'head, face, all face piercings, choker (0,0,1664,600)': (0, 0, 1664, 600),
           'his right arm and glove (0,600,640,1700)': (0, 600, 640, 1700),
           'his left arm and glove (1030,600,1664,1700)': (1030, 600, 1664, 1700),
           'midriff, navel skull, hips, jeans, boots (0,850,1664,2496)': (0, 850, 1664, 2496),
           'neckline band (640,560,1060,617)': (640, 560, 1060, 617),
           'image-left sleeve (560,600,659,840)': (560, 600, 659, 840),
           'image-right sleeve (1014,600,1120,840)': (1014, 600, 1120, 840),
           'hem band (640,834,1060,880)': (640, 834, 1060, 880)},
 'hisleft': {'head, face, piercings, choker (0,0,1664,594)': (0, 0, 1664, 594),
             'sleeve, arm, butt (833,0,1664,2496)': (833, 0, 1664, 2496),
             'below the hem (0,842,1664,2496)': (0, 842, 1664, 2496),
             'background far in front (0,0,593,2496)': (0, 0, 593, 2496)},
}
def crops(view, a, b):
    return {k: (sha(a[y0:y1, x0:x1]) == sha(b[y0:y1, x0:x1])) for k, (x0, y0, x1, y1) in CROPS[view].items()}

# ---------------- side
def contour_xy(a, y0, y1):
    c = MS.contour(a.astype(float), y0, y1)
    return np.array([c.get(y, np.nan) for y in range(y0, y1)], float)

def side_measure(a, can):
    st = MS.stats(a.astype(float))
    ys, cx, horiz, perp, ang = MS.profile(a.astype(float))
    sel = (ys >= 606) & (ys <= 830)
    d2 = np.abs(np.diff(cx, 2)); d2b = d2[sel[1:-1]]
    # lean: line through the actual contour at y 600 and y 835 (same rows as the review chord)
    c600, c835 = cx[0], cx[-1]
    lean = float(np.degrees(np.arctan2(abs(c600 - c835), 235)))
    # background around the new edge: changed pixels that are background in the result,
    # vs untouched background next to them (same rows, 30-90 px further out)
    l = lum(a); diff = np.any(a != can, -1)
    bg = (l > 140) & (np.abs(a[..., 0].astype(int) - a[..., 2]) < 14)
    bg4 = cv2.erode(bg.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)   # >4 px from any figure pixel
    nb = diff & bg4
    ref = np.zeros_like(nb); ref[594:842, 560:640] = True; ref &= bg4 & ~diff
    bgs_edge = dict(changed_px_within_4px_of_edge=int((diff & bg & ~bg4).sum()))
    hp = l - cv2.GaussianBlur(l, (0, 0), 1.5)
    hp8 = l - cv2.GaussianBlur(l, (0, 0), 8)
    bgs = dict(changed_bg_px=int(nb.sum()), changed_bg_mean=round(float(l[nb].mean()), 1) if nb.any() else None,
               untouched_bg_mean=round(float(l[ref].mean()), 1), hp1p5_changed=round(float(hp[nb].std()), 2) if nb.any() else None,
               hp1p5_untouched=round(float(hp[ref].std()), 2),
               hp8_changed=round(float(hp8[nb].std()), 2) if nb.any() else None, hp8_untouched=round(float(hp8[ref].std()), 2), **bgs_edge)
    def dist_bg(img):
        li = lum(img); bgi = (li > 140) & (np.abs(img[..., 0].astype(int) - img[..., 2]) < 14)
        dt = cv2.distanceTransform(bgi.astype(np.uint8), cv2.DIST_L2, 5)
        z = np.zeros_like(bgi); z[600:836, 560:780] = True
        hpi = li - cv2.GaussianBlur(li, (0, 0), 1.5)
        return li, dt, z & bgi, hpi
    la_, dta, za, hpa = dist_bg(a); lc_, dtc, zc, hpc = dist_bg(can)
    dm = {}
    for lo_, hi_ in ((5, 14), (14, 30)):
        ma = za & (dta >= lo_) & (dta < hi_); mc = zc & (dtc >= lo_) & (dtc < hi_)
        dm['%d-%dpx' % (lo_, hi_)] = dict(level_mean=round(float(la_[ma].mean()), 1), canon_mean=round(float(lc_[mc].mean()), 1),
                                          level_grain=round(float(hpa[ma].std()), 2), canon_grain=round(float(hpc[mc].std()), 2))
    bgs['distance_matched_front_of_edge'] = dm
    return dict(bow_perp=round(st['bow_perp'], 2), bow_at_y=st['at_y'], bow_horiz=round(st['bow_horiz'], 2),
                inward_min=round(st['inward_min'], 2), max_d2_606_830=float(d2b.max()), max_d2_all=float(d2.max()),
                lean_deg=round(lean, 2), every15=st['every15'], bg=bgs)

# ---------------- front
def edge_rows(a, y0=760, y1=806):
    w = MF.widths(a, range(y0, y1))
    return np.array([w[y][0] for y in range(y0, y1)], float), np.array([w[y][1] for y in range(y0, y1)], float)

def tick_components(a):
    l = lum(a)[660:692, 884:920] > 60
    lab, n = ndi.label(l, structure=np.ones((3, 3)))
    return int(n)

def print_mask(a):
    l = lum(a); r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    m = (l > 90) & (np.abs(r - b) < 30)
    m[:650] = False; m[820:] = False; m[:, :715] = False; m[:, 1000:] = False
    return m

LETTER_X = {'E': (725, 783), 'R': (784, 825), 'A': (826, 865), 'S+tick': (866, 912), 'E (last)': (913, 972)}
def letters(a):
    """print pixels (lum > 60, near-neutral) per letter column window: count and y extent."""
    l = lum(a); r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    import swell_front as SF
    m = (l > 60) & (l < 165) & (np.abs(r - b) < 30)
    m[:655] = False; m[822:] = False; m[:, :700] = False; m[:, 990:] = False
    out = {}
    for k, (x0, x1) in LETTER_X.items():
        ys, xs = np.nonzero(m[:, x0:x1 + 1])
        out[k] = [int(len(ys)), int(ys.min()), int(ys.max())]
    return out

def sharp(a):
    l = lum(a); m = print_mask(a)
    g = np.hypot(cv2.Sobel(l, cv2.CV_64F, 1, 0), cv2.Sobel(l, cv2.CV_64F, 0, 1))
    edge = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    return float(g[edge].mean()), float(l[m].mean()), int(m.sum())

def lowf_samples(a):
    l = lum(a)
    fab = ((l < 60) & ~cv2.dilate(print_mask(a).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).astype(np.float32)
    num = cv2.GaussianBlur(l.astype(np.float32) * fab, (0, 0), 10); den = cv2.GaussianBlur(fab, (0, 0), 10)
    lf = num / np.maximum(den, 1e-3)
    pts = {'his-right lobe (770,725)': (770, 725), 'sternum (842,725)': (842, 725), 'his-left lobe (915,725)': (915, 725),
           'under his-right lobe (770,800)': (770, 800), 'sternum low (842,795)': (842, 795), 'under his-left lobe (915,800)': (915, 800)}
    return {k: round(float(lf[y, x]), 1) for k, (x, y) in pts.items()}

def front_measure(a, can):
    eL, eR = edge_rows(a); cL, cR = edge_rows(can)
    ok = (eL > 680) & (cL > 680) & (eR < 1000) & (cR < 1000)
    w = MF.widths(a, range(770, 806, 5))
    l = lum(a); diff = np.any(a != can, -1)
    bg = (l > 140) & (np.abs(a[..., 0].astype(int) - a[..., 2]) < 16)
    bg2 = cv2.erode(bg.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    wedge_bg = dict(changed_bg_px_gt2_from_edge=int((diff & bg2).sum()), changed_bg_px_total=int((diff & bg).sum()),
                    max_change_on_bg_gt2_from_edge=int(np.abs(a.astype(int) - can.astype(int)).max(-1)[diff & bg2].max()) if (diff & bg2).any() else 0)
    return dict(wedge_bg=wedge_bg, widths={y: int(w[y][1] - w[y][0]) for y in w},
                width790=int(w[790][1] - w[790][0]),
                left_edge_out_px_max=float((cL - eL)[ok].max()), left_edge_in_px_max=float(max(0, (eL - cL)[ok].max())),
                right_edge_out_px_max=float((eR - cR)[ok].max()), right_edge_in_px_max=float(max(0, (cR - eR)[ok].max())),
                left_edge_max_d2=float(np.abs(np.diff(eL[ok], 2)).max()), right_edge_max_d2=float(np.abs(np.diff(eR[ok], 2)).max()),
                left_edge_max_d2_canon=float(np.abs(np.diff(cL[ok], 2)).max()), right_edge_max_d2_canon=float(np.abs(np.diff(cR[ok], 2)).max()),
                s_tick_components=tick_components(a), letters=letters(a), print_sharpness=sharp(a), lowf=lowf_samples(a))

if __name__ == '__main__':
    res = {}
    for view in ('front', 'hisleft'):
        _, _, can = load(CAN + 'clothed_%s.png' % view)
        _, _, old = load(OLD + 'clothed_%s.png' % view)
        res[view] = {}
        for tag, a in [('flat', can), ('old', old)] + [(s, load(L + s + '/%s.png' % view)[2]) for s in ('s1', 's2', 's3')]:
            r = {}
            if tag in ('s1', 's2', 's3'):
                size, mode, _ = load(L + tag + '/%s.png' % view)
                r.update(size=list(size), mode=mode, diff=diffinfo(a, can), crops=crops(view, a, can))
            r.update(side_measure(a, can) if view == 'hisleft' else front_measure(a, can))
            res[view][tag] = r
            print(view, tag, json.dumps(r)[:600])
    json.dump(res, open(L + 'measure.json', 'w'), indent=1, default=str)
