"""Stage 3: neck centred under the chin, symmetric neck/trapezius/collar-top (on top of stage 2).
Left half is built (neck piece from the source moved NECK_DX, trapezius line redrawn, skin fill,
mirrored-neck lines at the centre removed); the right half of the same zone is its mirror image,
under the right hair curtain and the head layer (face + jaw shadow, kept exactly)."""
import numpy as np, cv2, sys
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *

C0 = ld(RP + '../clothed_v14a.png'); B0 = ld(RP + '../repose/fr/bare_pre_freckles.png')
S2C = ld(RP + 'stage2_C.png'); S2B = ld(RP + 'stage2_B.png')
lab = np.load(RP + 'in/lab_C.npy')
yy, xx = np.mgrid[0:H, 0:W]
NECK_DX = -61
NL = 756          # neck left line centre (target); right line = 2C - NL = 844
TJ = 434          # trapezius / neck junction row
L0 = C0.max(2)

def build(S2, SRC):
    out = S2.copy()
    # ---------- head layer: face (hard) + jaw shadow (alpha; tapered at the chin, no neck sliver) ----------
    face = dil(lab == 19, 3)
    wa = np.zeros((H, W), np.float32)
    for x in range(799, 885):
        xs = x - HEAD_DX
        col = L0[340:440, xs] < 110
        best = (0, 0, 0)
        y = 0
        while y < len(col):
            if col[y]:
                y1 = y
                while y1 < len(col) and col[y1]: y1 += 1
                if y1 - y > best[0]: best = (y1 - y, 340 + y, 340 + y1 - 1)
                y = y1
            else: y += 1
        if best[0] == 0: continue
        _, st, en = best
        tt = np.clip((x - 799) / 24.0, 0, 1); tt = tt * tt * (3 - 2 * tt)
        thick = min(en - st + 1, 3 + 17 * tt)
        bot = st + thick - 0.5
        for y in range(st, int(bot) + 2):
            wa[y, x] = np.clip(bot - y + 0.5, 0, 1)
    wedge_old = np.zeros((H, W), np.uint8)
    cv2.fillPoly(wedge_old, [np.array([[812, 398], [900, 345], [912, 352], [912, 392], [860, 430], [818, 432]], np.int32)], 1)
    wedge_old = shift((wedge_old > 0) & (L0 < 120), HEAD_DX) & (xx >= 885) & (yy < 380)
    wa = np.maximum(wa, wedge_old.astype(np.float32))
    head = (shift(face, HEAD_DX), wa)

    # ---------- neck left half (target x 752..800), drawn: interior fill, edge line, rim ----------
    jl = np.array([[728, 357], [746, 370], [776, 389], [801, 405]], float)   # left jaw (target)
    jaw_y = lambda x: np.interp(x, jl[:, 0], jl[:, 1])
    src_int = SRC[432:447, 826:858].reshape(-1, 3)
    K = np.median(src_int[src_int.mean(1) > 120], 0)
    S2c = S2.copy()
    for x in range(750, 801):
        for y in range(TJ - 6, 452):
            S2c[y, x] = S2[452, x]
    for x in range(754, 801):
        top = int(np.floor(jaw_y(x))) - 1
        for y in range(top, 452):
            t = np.clip((y - (TJ - 4)) / 12.0, 0, 1)
            out[y, x] = K * (1 - t) + S2c[y, x] * t
    # rim light just inside the left edge
    RIM = np.array([196, 199, 214], np.float32)
    for y in range(408, TJ + 12):
        w = np.interp(y, [408, 424, TJ - 2, TJ + 10], [0, 1.5, 1.5, 0])
        for x in range(756, 763):
            a_ = np.clip(w + 0.5 - abs(x - 758.4), 0, 1) * 0.9
            out[y, x] = out[y, x] * (1 - a_) + RIM * a_
    # ---------- left trapezius: line from the collar corner to the neck junction ----------
    # collar (trim) inner top corner on the left: first non-red pixel right of the red trim, row 448
    r = S2[448].astype(int)
    red = (r[:, 0] - r[:, 1] > 60) & (r[:, 0] > 150)
    xs_red = np.nonzero(red[600:720])[0] + 600
    P0x = float(xs_red.max() + 2) if len(xs_red) else 666.0
    P0 = (P0x, 447.0); P1 = (NL - 1.0, float(TJ))
    TL = lambda x: P0[1] + (x - P0[0]) * (P1[1] - P0[1]) / (P1[0] - P0[0])
    # skin below the line: fill from clean skin of the band (rows 447..456) per column
    for x in range(int(P0x) - 2, NL - 1):
        ty = TL(x)
        colv = S2[447:458, x]
        ok = colv.mean(1) > 120
        if ok.sum() == 0: continue
        sk = np.median(colv[ok], 0)
        for y in range(int(np.floor(ty)) - 1, 448):
            out[y, x] = sk
    # hair above the line: S2 hair; where S2 shows the old line/skin just above TL, pull hair down
    for x in range(int(P0x) - 2, NL - 1):
        ty = TL(x)
        # nearest clean hair row above
        yh = int(np.floor(ty)) - 3
        for k in range(0, 18):
            v = S2[yh - k, x]
            if v.mean() > 110 and abs(v[0] - 184) < 25 and abs(v[1] - 150) < 25:
                break
        yh = yh - k
        for y in range(yh, int(np.floor(ty)) - 1):
            out[y, x] = S2[yh, x] if y > yh else out[y, x]
    # draw the line (anti-aliased, tapering 2.8 -> 2.1 px)
    LINE = np.array([22, 12, 8], np.float32)
    acc = np.zeros((H, W), np.float32)
    n = 200
    for i in range(n + 1):
        t = i / n
        px = P0[0] + (P1[0] - P0[0]) * t; py = P0[1] + (P1[1] - P0[1]) * t
        w = 1.45 - 0.35 * t
        x0, x1 = int(px - 4), int(px + 5); y0_, y1 = int(py - 4), int(py + 5)
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0_, y1))
        dd = np.hypot(X - px, Y - py)
        acc[y0_:y1, x0:x1] = np.maximum(acc[y0_:y1, x0:x1], np.clip(w + 0.5 - dd, 0, 1))
    a3 = acc[..., None]
    out = out * (1 - a3) + LINE * a3

    # edge line (x = NL - 0.5), from the jaw to TJ, tapering out by TJ + 14
    LN = np.array([16, 10, 9], np.float32)
    for y in range(int(jaw_y(NL)) - 2, TJ + 16):
        w = np.interp(y, [jaw_y(NL) - 2, TJ, TJ + 14], [1.35, 1.25, 0.0])
        for x in range(NL - 4, NL + 3):
            a_ = np.clip(w + 0.5 - abs(x - (NL - 0.5)), 0, 1)
            out[y, x] = out[y, x] * (1 - a_) + LN * a_

    # ---------- remove the mirrored neck line + rim at the centre: horizontal interpolation ----------
    XL, XR = 787, 813
    for y in range(TJ - 6, 486):
        t = np.linspace(0, 1, XR - XL + 1)[1:-1, None]
        v = out[y, XL] * (1 - t) + out[y, XR] * t
        f = 1.0 if y < 480 else np.clip((486 - y) / 6.0, 0, 1)
        out[y, XL + 1:XR] = out[y, XL + 1:XR] * (1 - f) + v * f
    return out, head

outC, headC = build(S2C, C0)
outB, headB = build(S2B, B0)

# ---------- right half = mirror of the left half, under the curtain and the head layer ----------
a = S2C.astype(int)
L2 = a.mean(2)
curt = np.zeros((H, W), bool)
for y in range(340, 446):
    d = np.nonzero(L2[y, 878:960] < 100)[0]
    if y <= 436 and len(d):
        curt[y, 878 + d.min() - 1:1300] = True
for x in range(895, 1000):
    d = np.nonzero(L2[425:446, x] < 100)[0]
    if len(d):
        yb = 425 + d.max()
        curt[300:yb + 2, x] = True
curt[300:446, 960:1300] = True
curt &= (xx > 870)
np.save(RP + 'gen/curtain_s3.npy', curt)

def mirror_right(out, head, S2):
    M = mirror(out)
    hm, wa = head
    zone = (xx >= C) & (xx <= 960) & (yy >= 352) & (yy <= 490) & ~curt & ~hm
    # skip collar/trim zone below the trims: keep stage-2 there (already symmetric)
    zone &= ~((yy > 447) & (xx > 900))
    a = zone.astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 0.6) * zone + 0.0
    a = np.where(zone, np.maximum(a, 0.5), 0)
    # fade at the bottom into stage 2
    t = np.clip((490 - yy) / 20.0, 0, 1)
    a = a * np.where(yy > 470, t, 1)
    a3 = a[..., None]
    o = out * (1 - a3) + M * a3
    # head layer from stage 2 exactly on top
    o[hm] = S2[hm]
    w3 = wa[..., None]
    o = o * (1 - w3) + S2 * w3
    return o

outC = mirror_right(outC, headC, S2C)
outB = mirror_right(outB, headB, S2B)
sv(outC, RP + 'stage3_C.png'); sv(outB, RP + 'stage3_B.png')
print('done')
