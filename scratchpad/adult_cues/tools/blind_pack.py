"""Blind-review pack: one composite per item (front | his-left on plain mid-grey), plus a half-size copy,
saved under per-judge code names. Same matte, scale, crop and canvas for every item.

Items: CTRL = chest_swell/final clothed_front/clothed_hisleft; A-D = adult_cues/merged/<ID>/.
"""
import os, sys, json, zlib, struct
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/adult_cues'
SWELL = SCR + '/chest_swell/final'
FLAT = SCR + '/venice_help/turnaround/final'
OUT = BASE + '/blind'
GREY = 128
SOLE = 2453
TARGET_H = 1000
MARGIN = 40      # px at output scale
GAP = 60         # px at output scale between the two views
BORDER = 30      # the source images have a light strip along the right and bottom edges; never part of the figure

MAP = {"j1": {"CTRL": "K7", "A": "M2", "B": "Q9", "C": "T4", "D": "W6"},
       "j2": {"CTRL": "R3", "A": "H8", "B": "N1", "C": "F5", "D": "Z2"},
       "j3": {"CTRL": "P4", "A": "X6", "B": "G2", "C": "L9", "D": "V3"}}


def src(item, view):
    if item == 'CTRL':
        d = SWELL if os.path.isdir(SWELL) else FLAT
        return os.path.join(d, 'clothed_%s.png' % view)
    return os.path.join(BASE, 'merged', item, '%s.png' % view)


def load(p):
    a = np.array(Image.open(p).convert('RGB'), dtype=np.uint8)
    assert a.shape == (2496, 1664, 3), (p, a.shape)
    return a


def local_bg(a):
    f = a.astype(np.float32)
    b0 = np.median(np.concatenate([f[:40].reshape(-1, 3), f[:, :40].reshape(-1, 3), f[:, -40:].reshape(-1, 3)]), 0)
    d = np.sqrt(((cv2.GaussianBlur(f, (0, 0), 2) - b0) ** 2).sum(-1))
    rough = cv2.dilate((d > 26).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0
    rough[:BORDER] = rough[-BORDER:] = True; rough[:, :BORDER] = rough[:, -BORDER:] = True   # light edge strip
    k = (~rough).astype(np.float32)
    num = cv2.GaussianBlur(f * k[..., None], (0, 0), 30)
    den = cv2.GaussianBlur(k, (0, 0), 30)[..., None]
    num2 = cv2.GaussianBlur(f * k[..., None], (0, 0), 120)
    den2 = cv2.GaussianBlur(k, (0, 0), 120)[..., None]
    fld = num / np.maximum(den, 1e-4)
    fld2 = num2 / np.maximum(den2, 1e-6)
    w = np.clip(den / 0.2, 0, 1)
    return fld * w + fld2 * (1 - w), rough


def matte(a, hole_max=2500):
    f = a.astype(np.float32)
    bl, _ = local_bg(a)
    d_s = np.sqrt(((cv2.GaussianBlur(f, (0, 0), 1.2) - bl) ** 2).sum(-1))
    core = d_s > 24
    core[:BORDER] = core[-BORDER:] = False; core[:, :BORDER] = core[:, -BORDER:] = False
    lab, n = ndi.label(core)
    sizes = ndi.sum(core, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool); keep[1:] = sizes >= 400
    core = keep[lab]
    # fill only small enclosed holes (light highlights inside the figure); big enclosed gaps stay background
    holes = ndi.binary_fill_holes(core) & ~core
    hl, hn = ndi.label(holes)
    if hn:
        hs = ndi.sum(holes, hl, range(1, hn + 1))
        small = np.zeros(hn + 1, bool); small[1:] = hs < hole_max
        core = core | small[hl]
    inner = cv2.erode(core.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    band = (cv2.dilate(core.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0) & ~inner
    d_raw = np.sqrt(((f - bl) ** 2).sum(-1))
    al = np.clip((d_raw - 10.0) / 40.0, 0, 1)
    alpha = np.where(inner, 1.0, np.where(band, al, 0.0)).astype(np.float32)
    out = f + (1 - alpha)[..., None] * (GREY - bl)
    out[alpha <= 0] = GREY
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), core, alpha


def bbox(m):
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def png_chunks(p):
    data = open(p, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    i, out = 8, []
    while i < len(data):
        ln = struct.unpack('>I', data[i:i + 4])[0]; t = data[i + 4:i + 8].decode('latin1'); out.append(t); i += 12 + ln
    return out


def main():
    items = ['CTRL', 'A', 'B', 'C', 'D']
    mats, figs = {}, {}
    for it in items:
        for v in ('front', 'hisleft'):
            a = load(src(it, v))
            m, core, alpha = matte(a)
            mats[(it, v)] = m
            figs[(it, v)] = core
    # one crop per view, the union over all items, so every canvas is identical in size
    crops = {}
    for v in ('front', 'hisleft'):
        bbs = [bbox(figs[(it, v)]) for it in items]
        crops[v] = (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
    crown_ctrl = min(bbox(figs[('CTRL', v)])[1] for v in ('front', 'hisleft'))
    s = TARGET_H / float(SOLE - crown_ctrl)
    y0 = min(crops[v][1] for v in crops); y1 = max(crops[v][3] for v in crops)
    pieces_w = {v: int(round((crops[v][2] - crops[v][0]) * s)) for v in crops}
    ph = int(round((y1 - y0) * s))
    W = MARGIN * 2 + pieces_w['front'] + GAP + pieces_w['hisleft']
    H = MARGIN * 2 + ph
    info = {'scale': s, 'crops': crops, 'y_range': (y0, y1), 'canvas': (W, H), 'grey': GREY, 'figure_heights': {}}
    composites = {}
    for it in items:
        can = np.full((H, W, 3), GREY, np.uint8)
        x = MARGIN
        for v in ('front', 'hisleft'):
            cx0, _, cx1, _ = crops[v]
            sub = mats[(it, v)][y0:y1, cx0:cx1]
            r = cv2.resize(sub, (pieces_w[v], ph), interpolation=cv2.INTER_AREA)
            can[MARGIN:MARGIN + ph, x:x + pieces_w[v]] = r
            fb = bbox(figs[(it, v)])
            info['figure_heights'][it + '_' + v] = round((SOLE - fb[1]) * s, 1)
            x += pieces_w[v] + GAP
        composites[it] = can
    files = {}
    for j, mp in MAP.items():
        os.makedirs(os.path.join(OUT, j), exist_ok=True)
        for it, code in mp.items():
            full = Image.fromarray(composites[it], 'RGB')
            half = full.resize((W // 2, H // 2), Image.LANCZOS)
            pf = os.path.join(OUT, j, code + '.png'); ph_ = os.path.join(OUT, j, code + '_half.png')
            for p in (pf, ph_):
                if os.path.exists(p):
                    os.remove(p)
            full.save(pf); half.save(ph_)
            for p in (pf, ph_):
                ch = png_chunks(p)
                assert set(ch) <= {'IHDR', 'IDAT', 'IEND'}, (p, ch)
            files.setdefault(j, []).append((code, it, pf, ph_))
    # canvas outside the placed figures must be exactly plain grey
    for it, can in composites.items():
        fig_area = np.zeros(can.shape[:2], bool)
        x = MARGIN
        for v in ('front', 'hisleft'):
            cx0, _, cx1, _ = crops[v]
            fm = figs[(it, v)][y0:y1, cx0:cx1].astype(np.uint8)
            fm = cv2.resize(fm, (pieces_w[v], ph), interpolation=cv2.INTER_NEAREST)
            fm = cv2.dilate(fm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
            fig_area[MARGIN:MARGIN + ph, x:x + pieces_w[v]] |= fm
            x += pieces_w[v] + GAP
        bgpx = can[~fig_area]
        info.setdefault('non_grey_bg_pixels', {})[it] = int(np.any(bgpx != GREY, axis=-1).sum())
    np.save(os.path.join(BASE, 'work', '_blind_shapes.npy'), np.array([W, H]))
    with open(os.path.join(BASE, 'work', '_blind_info.json'), 'w') as f:
        json.dump({'info': info, 'files': files}, f, indent=1, default=str)
    print(json.dumps({'info': info, 'files': files}, indent=1, default=str))
    # private check sheet (not in blind/): items in order, for visual QA
    sheet = np.concatenate([composites[it] for it in items], axis=1)
    Image.fromarray(sheet).resize((sheet.shape[1] // 2, sheet.shape[0] // 2), Image.LANCZOS).save(os.path.join(BASE, 'work', '_blind_qa_sheet.jpg'), quality=88)


if __name__ == '__main__':
    main()
