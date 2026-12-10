"""Stage 8: lighter ink on the bare toes (sub-pixel thinning of the heavy v14a re-ink, background side rebuilt
from the plain background plate, skin side from skin only, so no fringe), background cleanup beside the forearms
(old hand erase + ghost of the back view's forearm line at the hand seam), her-right shoulder-top outline restored
(mirror of her-left)."""
import numpy as np, cv2, sys
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *
from scipy import ndimage as ndi
SC = ld(RP + 'stage7_C.png'); SB = ld(RP + 'stage7_B.png')
C0 = ld(RP + '../clothed_v14a.png')
PLATE = np.concatenate([C0[:, 20:320]] * (W // 300 + 2), 1)[:, :W]
yy, xx = np.mgrid[0:H, 0:W]
INK = np.array([20, 12, 10], np.float32)

def thin_ink(img, win, kmax=1.6, keep=1.6, y_ramp=(2330, 2352)):
    """thin dark ink in window win=(x0,y0,x1,y1): each stroke loses up to kmax px per side, never below 2*keep px
    total. Coverage is normalised per stroke (dark-brown lines count as full ink), the edge is re-anti-aliased from
    a 4x distance field, and the ink keeps its own colour (its contribution over the base is scaled down)."""
    x0, y0, x1, y1 = win
    im = img[y0:y1, x0:x1].copy()
    pl = PLATE[y0:y1, x0:x1]
    mx = im.max(2); L = im.mean(2); sat = im.max(2) - im.min(2)
    a = np.clip((150 - mx) / 130.0, 0, 1)
    amax = np.maximum(ndi.maximum_filter(a, size=5), 0.3)
    c = np.clip(a / amax, 0, 1) * (a > 0.03)
    S = 4
    c_hi = cv2.resize(c, (c.shape[1] * S, c.shape[0] * S), interpolation=cv2.INTER_LINEAR)
    m_hi = c_hi > 0.5
    D = ndi.distance_transform_edt(m_hi) / S
    Dmax = ndi.maximum_filter(D, size=6 * S + 1)
    ramp = np.clip((np.arange(y0, y1) - y_ramp[0]) / float(y_ramp[1] - y_ramp[0]), 0, 1)
    k = np.minimum(kmax * np.repeat(ramp, S)[:, None], np.maximum(Dmax - keep, 0)) * m_hi
    keep_hi = (D > k).astype(np.float32)
    c_thin = cv2.resize(keep_hi, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA)
    k_lo = cv2.resize(k.astype(np.float32), (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA)
    w = np.clip(k_lo / 0.15, 0, 1)                      # 0 where the stroke is not thinned: untouched
    c_new = np.minimum(c, c * (1 - w) + c_thin * w)
    ink = c > 0.03
    bgc = (sat < 12) & (np.abs(L - pl.mean(2)) < 7) & ~ink
    lab, n = ndi.label(bgc)
    if n:
        sz = ndi.sum(bgc, lab, range(1, n + 1)); bgc = np.isin(lab, 1 + np.nonzero(sz > 400)[0])
    skin = ~ink & ~dil(bgc, 1)
    d_bg = ndi.distance_transform_edt(~bgc); d_sk = ndi.distance_transform_edt(~skin)
    bg_side = d_bg < d_sk
    known_sk = skin & ~dil(ink, 1)
    base_sk = cv2.inpaint(np.clip(im, 0, 255).astype(np.uint8), (~known_sk).astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(np.float32)
    base = np.where(bg_side[..., None], pl, base_sk)
    f = np.where(c > 0.03, c_new / np.maximum(c, 1e-3), 1.0)[..., None]
    rec = base + (im - base) * f
    m = ink & (c_new < c - 0.02)
    im[m] = rec[m]
    out = img.copy(); out[y0:y1, x0:x1] = im
    np.save(RP + 'gen/thin_mask.npy', m)
    return out

same = (np.abs(SC - SB).max(2) <= 2)
WINF = (560, 2300, 1060, 2440)
SB = thin_ink(SB, WINF)
take = same.copy(); take[:WINF[1]] = False; take[WINF[3]:] = False
SC[take] = SB[take]

# background beside the forearms (rows 900-1061): pixels outside the outline back to the plain background
for img in (SC, SB):
    L = img.mean(2)
    for y in range(900, 1062):
        d = np.nonzero(L[y, 440:540] < 70)[0]
        if len(d):
            xo = 440 + d.min()
            seg = slice(400, xo - 3)
            dev = np.abs(img[y, seg] - PLATE[y, seg]).max(1)
            sel = np.arange(400, xo - 3)[dev > 4]
            img[y, sel] = PLATE[y, sel]
        d = np.nonzero(L[y, 1060:1160] < 70)[0]
        if len(d):
            xo = 1060 + d.max()
            sel = np.arange(xo + 4, 1200)
            dev = np.abs(img[y, sel] - PLATE[y, sel]).max(1)
            sel = sel[dev > 4]
            img[y, sel] = PLATE[y, sel]
    # ghost of the back view's forearm line just outside the outline at the hand seam (rows 990-1041):
    # the outline is the largest dark component; everything outside it goes back to the background
    for (wx0, wx1, outer) in ((455, 520, 'L'), (1080, 1145, 'R')):
        y0_, y1_ = 985, 1042
        dk = L[y0_:y1_, wx0:wx1] < 90
        lab, n = ndi.label(dk, structure=np.ones((3, 3)))
        if not n: continue
        big = lab == (1 + int(np.argmax(ndi.sum(dk, lab, range(1, n + 1)))))
        for j in range(y1_ - y0_):
            xs_ = np.nonzero(big[j])[0]
            if not len(xs_): continue
            y = y0_ + j
            if y < 995: continue
            if outer == 'R':
                xo = wx0 + xs_.max()
                img[y, xo + 3:1200] = PLATE[y, xo + 3:1200]
                img[y, xo + 2] = 0.4 * img[y, xo + 2] + 0.6 * PLATE[y, xo + 2]
            else:
                xo = wx0 + xs_.min()
                img[y, 400:xo - 2] = PLATE[y, 400:xo - 2]
                img[y, xo - 2] = 0.4 * img[y, xo - 2] + 0.6 * PLATE[y, xo - 2]

# her-right shoulder top (x 600-640): the outline faded to grey where the hair used to cover it; take her-left's
# line and the sleeve/skin under it (mirror), keep the background above it
for img in (SC, SB):
    M = mirror(img)
    Lm = M.mean(2)
    for x in range(600, 641):
        col = Lm[434:447, x]
        if col.min() >= 110: continue
        r0 = 434 + int(np.argmin(col))
        while r0 > 430 and Lm[r0 - 1, x] < 110: r0 -= 1     # top of the outline run that holds the darkest pixel
        if x < 637:
            img[r0:447, x] = M[r0:447, x]
        else:
            seg = slice(r0, 447)
            dk = M[seg, x].mean(1) < img[seg, x].mean(1)
            tmp = img[seg, x]; tmp[dk] = M[seg, x][dk]; img[seg, x] = tmp
        aa = np.clip((200 - Lm[r0 - 1, x]) / 190.0, 0, 1) * 0.8
        img[r0 - 1, x] = img[r0 - 1, x] * (1 - aa) + INK * aa
# neck/shoulder seam (stage-3 mirror): the hair over the trapezius had a flat, unlined bottom edge on both sides
# (x 675-718 and its mirror), and on her left the collar trim's top was tan between its two edge lines with a
# light hair patch above it. Hair bottom gets the trapezius line continued along it; on her left the skin under
# the hair curtain comes back from stage 2, the trim is red up to the curtain and the bare tan edge follows it.
S2C = ld(RP + 'stage2_C.png'); S2B = ld(RP + 'stage2_B.png')
LINE = np.array([22, 12, 8], np.float32)
extL = [(722.0, 447.3), (705.0, 447.2), (690.0, 447.5), (679.0, 448.0), (673.0, 448.6)]
extR = [(878.0, 447.3), (895.0, 447.2), (908.0, 446.9), (918.0, 445.6), (925.0, 443.8), (929.0, 441.8)]
pr = catmull(extR, 40)
ly = np.interp(np.arange(W), pr[:, 0], pr[:, 1], left=np.nan, right=np.nan)
for img, S2, nm in ((SC, S2C, 'C'), (SB, S2B, 'B')):
    # her left: skin under the curtain from stage 2 (below the continued line)
    for x in range(905, 952):
        top = 441 if x >= 926 else int(np.floor(ly[x] + 1.0))
        img[top:448, x] = S2[top:448, x]
    if nm == 'C':
        # trim top: red between its two edge lines up to the curtain outline
        rz = img[456:461, 936:944].reshape(-1, 3)
        RED = np.median(rz[(rz[:, 0] - rz[:, 1] > 90) & (rz.mean(1) > 80)], 0)
        for x in range(937, 947):
            for y in range(443, 456 if x < 941 else 455):
                v = img[y, x]
                if v.mean() > 60 and not (v[0] - v[1] > 90 and abs(v.mean() - RED.mean()) < 8):
                    img[y, x] = RED
        edge = stroke_alpha((H, W), [(935.6, 450.0), (936.4, 446.0), (937.2, 442.0)], [0.9, 0.9, 0.9]) * (yy <= 450)
        img[:] = put(img, edge, LINE)
    else:
        # bare: tan left of the trim's left edge (x < 935.5), pale under the trim (rows 443-455)
        for y in range(443, 456):
            tan = img[y, 929].copy(); pale = img[y, 951].copy()
            for x in range(930, 950):
                t = np.clip((x - 934.5) / 2.0, 0, 1); t = t * t * (3 - 2 * t)
                img[y, x] = tan * (1 - t) + pale * t
    al = np.maximum(stroke_alpha((H, W), extL, [1.15, 1.1, 1.0, 0.8, 0.45]),
                    stroke_alpha((H, W), extR, [1.15, 1.1, 1.05, 1.0, 1.0, 1.1]))
    img[:] = put(img, al, LINE)
# clothed: pink patch breaking the underbust trim's top edge on her right (x 741-757, rows 590-595):
# the edge and the shirt above it interpolated across from the clean columns either side
for y in range(589, 596):
    l, r = SC[y, 739].copy(), SC[y, 759].copy()
    for x in range(740, 759):
        t = (x - 739) / 20.0
        SC[y, x] = l * (1 - t) + r * t
# bare: the underbust fold line (thin, aliased) met the redrawn breast-side stroke with a 1.5 px jog and a width
# jump at x 881 (and its mirror). One tapered stroke from the fold into the breast line, both sides.
LNC = np.array([18, 11, 9], np.float32)
ub = [(846.0, 634.5), (856.0, 638.5), (866.0, 641.7), (876.0, 644.1), (886.0, 645.4), (896.0, 645.3), (908.0, 642.0)]
ubw = [0.55, 0.7, 0.85, 1.0, 1.15, 1.2, 1.2]
for pts in (ub, [(2 * C - x, y) for x, y in ub]):
    er = poly_mask(pts[:-1], 3) & (SB.mean(2) < 120)
    SB = inpaint(SB, er, 3)
    SB = put(SB, stroke_alpha((H, W), pts, ubw), LNC)
# clothed: her-right pocket lining's lower edge was an aliased 1-px stair-step; redrawn anti-aliased on a fitted curve
L_ = SC.mean(2)
xs_, ys_ = [], []
for x in range(584, 645):
    c = L_[1135:1185, x]; d = np.clip(110 - c, 0, None)
    if d.sum() > 0:
        xs_.append(x); ys_.append((d * np.arange(len(c))).sum() / d.sum() + 1135)
pf = np.polyfit(xs_, ys_, 2)
src = SC.copy()
for x in range(582, 648):
    yv = np.polyval(pf, x); y0 = int(np.floor(yv))
    wx = np.clip(min(x - 582, 647 - x) / 3.0, 0, 1)
    up = src[y0 - 6:y0 - 3, x].mean(0); dn = src[y0 + 4:y0 + 7, x].mean(0)
    for y in range(y0 - 3, y0 + 4):
        base = up if y < yv else dn
        SC[y, x] = src[y, x] * (1 - wx) + base * wx
pts = [(x, float(np.polyval(pf, x))) for x in (582, 600, 618, 636, 648)]
SC = put(SC, stroke_alpha((H, W), pts, [1.0, 1.05, 1.1, 1.15, 1.15]), LNC)
sv(SC, RP + 'stage8_C.png'); sv(SB, RP + 'stage8_B.png')
print('done')
