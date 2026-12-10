"""Build M1-M4 into mouth/options/<M>/ (front.png, mouth_3x.png, checks.json) and mouth/work/lineup.jpg.
Pixel / vector repaint only. Every pixel outside the mouth mask (and, for M2 only, the nose box) is the base's own."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import mouthlib as M, options as O

OUT = M.MOUTH + '/options'
WORK = M.MOUTH + '/work'
MASK_BOX = (806, 445, 879, 481)   # mouth mask (rounded rect), feathered 1 px inside


def mouth_mask():
    m = np.zeros((2496, 1664), np.uint8)
    x0, y0, x1, y1 = MASK_BOX
    r = 7
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1)
    cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        cv2.circle(m, (cx, cy), r, 255, -1)
    hard = m > 0
    soft = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), 0.8) * hard
    return hard, soft


def lab(rgb):
    a = np.asarray(rgb, np.uint8).reshape(1, -1, 3)
    return cv2.cvtColor(a, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32) * [100 / 255, 1, 1] - [0, 128, 128]


def dE(c1, c2):
    return float(np.linalg.norm(lab(c1)[0] - lab(c2)[0]))


def lip_regions(img, info):
    x0, y0, x1, y1 = M.ROI
    f = img[y0:y1, x0:x1].astype(np.float32)
    rg = f[..., 0] - f[..., 1]
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    lipish = (rg >= 58) & (lum > 95)
    up = lipish & (yy >= info['U1'] + 1.0) & (yy <= info['L1'] - 1.5)
    lo = lipish & (yy >= info['Lb1'] + 1.5) & (yy <= info['D1'] - 1.0)
    return f, up, lo, lipish, lum


def checks(base, out, k, o, g, info, hard, extra_box=None):
    C = {}
    diff = (out != base).any(-1)
    allowed = hard.copy()
    if extra_box:
        x0, y0, x1, y1 = extra_box; allowed[y0:y1, x0:x1] = True
    C['changed_px'] = int(diff.sum())
    C['changed_outside_allowed_px'] = int((diff & ~allowed).sum())
    ys, xs = np.where(diff & hard)
    C['changed_bbox_mouth'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    # jaw / chin outline (dark line pixels under the mouth, away from the bites) byte-identical
    jaw = np.zeros_like(hard); jaw[470:520, 760:920] = True
    lumB = base.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    jawpx = jaw & (lumB < 120) & ~ndi.binary_dilation(np.zeros_like(hard), iterations=1)
    for (bx, by) in M.BITES0.values():
        jawpx[int(by) - 8:int(by) + 9, int(bx) - 8:int(bx) + 9] = False
    C['jaw_outline_px'] = int(jawpx.sum())
    C['jaw_outline_changed_px'] = int((diff & jawpx).sum())
    # width (lip pixels, rows 446-470)
    x0, y0, x1, y1 = M.ROI
    f, up, lo, lipish, lum = lip_regions(out, info)
    _, upB, loB, lipB, _ = lip_regions(base, BASE_INFO)
    cols = np.where((lipish | (lum < 90))[446 - y0:466 - y0, :].any(0))[0] + x0
    # restrict to the lip band (exclude the bites: they sit lower than row 466 except near corners)
    C['corners_geometry'] = dict(his_right=[round(g.cr[0], 1), round(g.cr[1], 1)], his_left=[round(g.cl[0], 1), round(g.cl[1], 1)])
    C['width_geometry_px'] = round(g.cl[0] - g.cr[0], 1)
    C['his_right_corner_vs_chord_px'] = round(float(M.CHORD(g.cr[0]) - g.cr[1]), 2)   # >= 0: at or above the chord
    C['his_left_corner_vs_chord_px'] = round(float(M.CHORD(g.cl[0]) - g.cl[1]), 2)
    # colours (medians) vs the base measured the same way
    up_med = np.median(f[up], 0); lo_med = np.median(f[lo], 0)
    fb = base[y0:y1, x0:x1].astype(np.float32)
    upB_med = np.median(fb[upB], 0); loB_med = np.median(fb[loB], 0)
    C['upper_lip_median'] = '#%02X%02X%02X' % tuple(int(round(v)) for v in up_med)
    C['lower_lip_median'] = '#%02X%02X%02X' % tuple(int(round(v)) for v in lo_med)
    C['upper_lip_dE_vs_base'] = round(dE(up_med, upB_med), 2)
    C['lower_lip_dE_vs_base'] = round(dE(lo_med, loB_med), 2)
    C['upper_lip_dE_vs_C47372'] = round(dE(up_med, M.hexc('#C47372')), 2)
    C['lower_lip_dE_vs_D88989'] = round(dE(lo_med, M.hexc('#D88989')), 2)
    # skin round the mouth: inside the mask, >= 3 px from lips and bites
    sk = hard[y0:y1, x0:x1].copy()
    near = ndi.binary_dilation(lipish | (lum < 120), iterations=3)
    nearB = ndi.binary_dilation(lipB | (fb @ np.array([0.299, 0.587, 0.114], np.float32) < 120), iterations=3)
    skin = sk & ~near & ~nearB
    C['skin_ring_px'] = int(skin.sum())
    C['skin_dE_vs_base'] = round(dE(np.median(f[skin], 0), np.median(fb[skin], 0)), 2)
    # bites: dark blobs below the lips
    dark = (lum < 60)
    dark_low = dark & (np.mgrid[y0:y1, x0:x1][0] >= 460)
    labl, n = ndi.label(dark_low)
    blobs = []
    for i in range(1, n + 1):
        ys_, xs_ = np.where(labl == i)
        if len(ys_) < 10 or (xs_.max() - xs_.min()) < 3 or (ys_.max() - ys_.min()) < 3 or not (810 <= xs_.mean() + x0 <= 872):
            continue
        cy, cx = ys_.mean() + y0, xs_.mean() + x0
        col = int(round(cx)) - x0
        lipcol = np.where(lipish[:, col])[0]
        lipcol = lipcol[lipcol + y0 < ys_.min() + y0]
        lip_bottom = (lipcol.max() + y0) if len(lipcol) else None
        blobs.append(dict(centre=[round(cx, 1), round(cy, 1)], core_px=int(len(ys_)),
                          core_wh=[int(xs_.max() - xs_.min() + 1), int(ys_.max() - ys_.min() + 1)],
                          skin_gap_to_lower_lip_px=(int(ys_.min() + y0 - lip_bottom - 1) if lip_bottom is not None else None)))
    C['bites'] = blobs
    # line core thickness: per column, count of very dark pixels in the lip band (bites excluded)
    band = (np.mgrid[y0:y1, x0:x1][0] >= np.floor(info['U1'])) & (np.mgrid[y0:y1, x0:x1][0] <= np.ceil(info['D1']))
    core = (lum < 70) & band & ~ndi.binary_dilation(dark_low & (labl > 0), iterations=2)
    C['line_core_max_px_per_column'] = int(core.sum(0).max())
    # teeth: near-white, low-saturation pixels in the mouth band
    sat = f.max(-1) - f.min(-1)
    teeth = (lum > 200) & (sat < 30) & band & (np.mgrid[y0:y1, x0:x1][1] > 826) & (np.mgrid[y0:y1, x0:x1][1] < 862)
    tys, txs = np.where(teeth)
    C['teeth_px'] = int(teeth.sum())
    C['teeth_bbox'] = [int(txs.min() + x0), int(tys.min() + y0), int(txs.max() + x0), int(tys.max() + y0)] if len(txs) else None
    return C


BASE_INFO = None


def build_one(base, clean, m, k, hard, soft):
    o = O.OPT[k]
    g = M.Geo(o['line'], o.get('sU'), o.get('sD'), gap=o.get('gap'))
    mx, my, info = M.build_map(m, g)
    w = M.remap(clean, mx, my)
    x0, y0, x1, y1 = M.ROI
    f = base.astype(np.float32).copy()
    f[y0:y1, x0:x1] = w
    O.POST[k](f, g, info)
    for s in 'RL':
        patch, al, xy = M.cut_bite(base, M.BITES0[s])
        M.paste_bite(f, patch, al, xy, o['bites'][s])
    edited = np.clip(np.rint(f), 0, 255).astype(np.uint8)
    out = base.astype(np.float32) * (1 - soft[..., None]) + edited.astype(np.float32) * soft[..., None]
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    out[~hard] = base[~hard]
    lost = int(((edited != base).any(-1) & ~hard).sum())
    log = dict(cut_by_mask_px=lost)
    extra = None
    if k == 'M2':
        nb, nlog = M.lower_nose_blush(out)
        bx0, by0, bx1, by1 = M.NOSE_BOX
        nz = np.zeros_like(hard); nz[by0:by1, bx0:bx1] = True
        out = np.where(nz[..., None], nb, out)
        log['nose_blush'] = nlog
        extra = M.NOSE_BOX
    bites_new = {s: [round(M.BITES0[s][0] + o['bites'][s][0], 1), round(M.BITES0[s][1] + o['bites'][s][1], 1)] for s in 'RL'}
    log['bites_moved_to'] = bites_new
    return out, g, info, log, extra


def mouth3x(base, out, path):
    b = (800, 436, 890, 486); s = 3
    A = Image.fromarray(base).crop(b).resize(((b[2] - b[0]) * s, (b[3] - b[1]) * s), Image.NEAREST)
    B = Image.fromarray(out).crop(b).resize(((b[2] - b[0]) * s, (b[3] - b[1]) * s), Image.NEAREST)
    c = Image.new('RGB', (A.width * 2 + 12, A.height + 22), (255, 255, 255))
    c.paste(A, (0, 22)); c.paste(B, (A.width + 12, 22))
    d = ImageDraw.Draw(c)
    d.text((4, 5), 'base', fill=(0, 0, 0)); d.text((A.width + 16, 5), path.split('/')[-2], fill=(0, 0, 0))
    M.save(np.asarray(c), path)


def main():
    global BASE_INFO
    base = M.load_base()
    m = M.measure(base)
    _, _, BASE_INFO = M.build_map(m, M.Geo(list(zip(m['xs'], m['L']))))
    clean, _ = M.remove_bites(base)
    hard, soft = mouth_mask()
    res = {}
    for k in ['M1', 'M2', 'M3', 'M4']:
        out, g, info, log, extra = build_one(base, clean, m, k, hard, soft)
        d = OUT + '/' + k
        os.makedirs(d, exist_ok=True)
        M.save(out, d + '/front.png', optimize=False)
        mouth3x(base, out, d + '/mouth_3x.png')
        C = checks(base, out, k, O.OPT[k], g, info, hard, extra)
        C.update(log)
        with open(M._ok_path(d + '/checks.json'), 'w') as fh:
            json.dump(C, fh, indent=1)
        res[k] = (out, C)
        print(k, json.dumps(C))
    # base itself through the same checks (sanity)
    Cb = checks(base, base, 'base', None, M.Geo(list(zip(m['xs'], m['L']))), BASE_INFO, hard)
    with open(M._ok_path(WORK + '/checks_base.json'), 'w') as fh:
        json.dump(Cb, fh, indent=1)
    print('base', json.dumps(Cb))
    lineup(base, res)


def label(im, text):
    c = Image.new('RGB', (im.width, im.height + 26), (255, 255, 255))
    c.paste(im, (0, 26))
    ImageDraw.Draw(c).text((6, 7), text, fill=(0, 0, 0))
    return c


def lineup(base, res):
    names = [('Base', base)] + [('%s %s' % (k, O.OPT[k]['name']), res[k][0]) for k in ['M1', 'M2', 'M3', 'M4']]
    full = [label(Image.fromarray(im).resize((416, 624), Image.LANCZOS), n) for n, im in names]
    fb = (740, 300, 945, 505)
    face = [label(Image.fromarray(im).crop(fb).resize((410, 410), Image.LANCZOS), n + ' (face 2x)') for n, im in names]
    W = sum(i.width for i in full) + 10 * 6
    H = full[0].height + face[0].height + 30
    c = Image.new('RGB', (W, H), (255, 255, 255))
    x = 10
    for a, b in zip(full, face):
        c.paste(a, (x, 5)); c.paste(b, (x, full[0].height + 20)); x += a.width + 10
    os.makedirs(WORK, exist_ok=True)
    c.save(M._ok_path(WORK + '/lineup.jpg'), quality=92)


if __name__ == '__main__':
    main()
