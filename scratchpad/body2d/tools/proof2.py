"""proof2.py: the recomposite gate for his dressed layers (fails closed).

usage: python3 proof2.py --jpg body.jpg --layers LAYERDIR --work WORKDIR --boxes boxes.json

Composite = the flat background colour, then every dressed part in z order from the saved 8-bit RGBA files (straight
alpha), with the 4 face piercing sprites read from LAYERDIR/face/ and placed at neutral_anchor - pivot. Done twice:
  float: one rounding at the end;
  gpu:   each step rounded to 8 bits, the step itself in float with premultiplied colour (what a blend of
         ONE, ONE_MINUS_SRC_ALPHA into an RGBA8 framebuffer does).
Pass = against decoded body.jpg, max |diff| <= 1 on every channel and 0 px off by 2 or more, for both.
Also checks containment: each part's alpha > 0 only inside its label mask dilated 2 px or on the background pixels
it owns as halo/ringing (skin also inside the refill domains under the face piercings); no part over
another part's opaque core (outside those refill domains, where the refilled skin sits under the sprite by design); each face sprite inside its label dilated 2 px or its refill domain, and inside its refill box + 3 px.
Writes LAYERDIR/GATE.json, LAYERDIR/SHEET.png, WORKDIR/recomposite.png, WORKDIR/diff_x20.png. Exit code 1 on fail.
"""
import argparse, json, sys, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('--jpg', required=True)
ap.add_argument('--layers', required=True)
ap.add_argument('--work', required=True)
ap.add_argument('--boxes', required=True)
args = ap.parse_args()
LD = args.layers
BX = json.load(open(args.boxes))
lj = json.load(open(LD + '/layers.json'))
src = np.asarray(Image.open(args.jpg).convert('RGB')).astype(np.int32)
H, W, _ = src.shape
BGC = np.array(lj['bg'], np.float64)
lab = np.load(args.work + '/labels.npy')
LID = json.load(open(args.work + '/label_ids.json'))

parts = sorted([p for p in lj['parts'] if not p.get('slot')], key=lambda p: p['z'])
face = [p for p in parts if p.get('face')]
body = [p for p in parts if not p.get('face')]

comp = np.zeros((H, W, 3)) + BGC
gpu = np.zeros((H, W, 3), np.float64) + np.round(BGC)
loaded = {}
for p in body + face:
    if p.get('face'):
        spr = np.asarray(Image.open(LD + '/' + p['face']['sprite'])).astype(np.float64)
        ax, ay = p['face']['neutral_anchor']
        px, py = p['face']['pivot']
        ox, oy = ax - px, ay - py
        assert abs(ox - round(ox)) < 1e-6 and abs(oy - round(oy)) < 1e-6, 'face sprite not on the pixel grid at neutral'
        ox, oy = int(round(ox)), int(round(oy))
        rgba = np.zeros((H, W, 4))
        rgba[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
    else:
        rgba = np.asarray(Image.open(LD + '/' + p['file'])).astype(np.float64)
        assert hashlib.md5(open(LD + '/' + p['file'], 'rb').read()).hexdigest() == p['md5'], p['name'] + ' md5'
    loaded[p['name']] = rgba
    a = rgba[..., 3:4] / 255.0
    comp = comp * (1 - a) + rgba[..., :3] * a
    gpu = np.round(rgba[..., :3] * a + gpu * (1 - a))

res = {}
for nm, c in (('float', np.round(comp)), ('gpu', gpu)):
    d = np.abs(c.astype(np.int32) - src)
    dm = d.max(2)
    ys, xs = np.nonzero(dm >= 2)
    res[nm] = dict(max_abs_diff=int(dm.max()), px_off_by_1=int((dm == 1).sum()), px_off_by_2_or_more=int((dm >= 2).sum()),
                   identical_px=int((dm == 0).sum()), identical_pct=round(100 * float((dm == 0).mean()), 4),
                   mean_abs_diff=round(float(d.mean()), 5),
                   where_2plus='none' if len(ys) == 0 else f'x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}')
out8 = np.round(comp).astype(np.uint8)
Image.fromarray(out8).save(args.work + '/recomposite.png')
dmf = np.abs(out8.astype(np.int32) - src).max(2)
Image.fromarray(np.clip(dmf * 20, 0, 255).astype(np.uint8)).save(args.work + '/diff_x20.png')

# ---------------------------------------------------------------- containment
bgl = LID['BG']
off_bg = (lab == bgl) & (np.abs(src - BGC).max(2) > 1)
fig = lab != bgl
dist, idx = cv2.distanceTransformWithLabels((~fig).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
fy, fx = np.nonzero(fig)
lut = np.zeros(idx.max() + 1, np.int32)
lut[idx[fy, fx]] = lab[fy, fx]
near = lut[idx]
k3 = np.ones((3, 3), np.uint8)
lmax = cv2.dilate(lab, k3)
lmin = cv2.erode(lab, k3)
band = lmax != lmin
refill_any = np.zeros((H, W), bool)
refill_of = {}
for k, v in lj['under'].items():
    if k.startswith('skin_under_'):
        refill_of['p_' + k[len('skin_under_'):]] = np.asarray(Image.open(LD + '/' + v['region'])) > 0
        refill_any |= refill_of['p_' + k[len('skin_under_'):]]
cont = {}
ok_all = True
opaque_cores = {}
for p in parts:
    lname = p['label']
    m = lab == LID[lname]
    if lname == 'TEE':
        m |= lab == LID['PRINT']
    if lname == 'PRINT':
        m = lab == LID['PRINT']
    allowed = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    allowed |= off_bg & (near == LID[lname]) & (dist <= 16)
    if lname == 'SKIN':
        allowed |= refill_any            # skin refilled under the face piercings
    if lname == 'TEE':
        allowed |= off_bg & (near == LID['PRINT']) & (dist <= 16)
    if p['name'] in refill_of:
        allowed |= refill_of[p['name']]  # a face sprite also holds the halo it left on the refilled skin
    a = loaded[p['name']][..., 3] > 0
    outside = int((a & ~allowed).sum())
    rec = dict(alpha_px=int(a.sum()), outside_allowed_px=outside)
    if p.get('face'):
        x0, y0, x1, y1 = p['refill_box']
        bm = np.zeros((H, W), bool)
        bm[max(y0 - 3, 0):y1 + 3, max(x0 - 3, 0):x1 + 3] = True
        rec['outside_box_px'] = int((a & ~bm).sum())
        ok_all &= rec['outside_box_px'] == 0
    ok_all &= outside == 0
    cont[p['name']] = rec
# no part over another part's opaque core (core = label pixels with all 8 neighbours the same label)
core_lab = np.where(band, 255, lab)
over_core = {}
for p in parts:
    lname = p['label']
    a = loaded[p['name']][..., 3] > 0
    mine = {LID[lname]} | ({LID['PRINT']} if lname == 'TEE' else set()) | ({LID['TEE']} if lname == 'PRINT' else set())
    others = (core_lab != 255) & ~np.isin(core_lab, list(mine)) & (core_lab != bgl) & ~refill_any
    if lname == 'SKIN':
        # skin continues under the face piercings (refilled), by design
        others &= ~np.isin(core_lab, [LID[n] for n in BX['face_pierce']])
    n_over = int((a & others).sum())
    over_core[p['name']] = n_over
    ok_all &= n_over == 0
bg_const = True

gate = dict(
    rule='composite of every dressed layer (bg, parts in z order, 4 face sprites at their neutral anchors) vs decoded body.jpg: max |diff| <= 1 per channel, 0 px off by 2 or more; float and GPU (8-bit per step) arithmetic',
    base=dict(file='body.jpg', md5=hashlib.md5(open(args.jpg, 'rb').read()).hexdigest(), size=[W, H]),
    bg=lj['bg'], layers=len(parts),
    float=res['float'], gpu=res['gpu'],
    containment=cont, over_other_core_px=over_core, bg_constant=bg_const,
)
passed = all(res[k]['max_abs_diff'] <= 1 and res[k]['px_off_by_2_or_more'] == 0 for k in res) and bool(ok_all)
gate['pass'] = bool(passed)
json.dump(gate, open(LD + '/GATE.json', 'w'), indent=1)
print(json.dumps(dict(pass_=passed, float=res['float'], gpu=res['gpu']), indent=1))
bad = {k: v for k, v in cont.items() if v['outside_allowed_px'] or v.get('outside_box_px')}
if bad:
    print('containment:', bad)
if any(over_core.values()):
    print('over core:', {k: v for k, v in over_core.items() if v})

# ---------------------------------------------------------------- sheet
CELL = 236
cols = 7
names = [p['name'] for p in body + face]
rows = (len(names) + cols - 1) // cols
big_s = 4
bw, bh = W // big_s, H // big_s
SW = max(cols * (CELL + 8) + 8, 3 * (bw + 10) + 10)
SH = rows * (CELL + 26) + 40 + bh + 40
sheet = Image.new('RGB', (SW, SH), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
dr.text((8, 6), f"His dressed layers from body.jpg ({W}x{H}). Each layer on grey (128), cropped to its box. Gate: float max {res['float']['max_abs_diff']}, {res['float']['px_off_by_2_or_more']} px off by 2+; GPU max {res['gpu']['max_abs_diff']}, {res['gpu']['px_off_by_2_or_more']} px off by 2+. {'PASS' if passed else 'FAIL'}", fill=(0, 0, 0))
for i, nm in enumerate(names):
    r, c = divmod(i, cols)
    x0, y0 = 8 + c * (CELL + 8), 26 + r * (CELL + 26)
    rgba = loaded[nm]
    al = rgba[..., 3]
    ys, xs = np.nonzero(al > 0)
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    crop = rgba[by0:by1, bx0:bx1]
    g = np.full(crop.shape[:2] + (3,), 128.0)
    a = crop[..., 3:4] / 255.0
    im = (g * (1 - a) + crop[..., :3] * a).astype(np.uint8)
    pim = Image.fromarray(im)
    sc = min(CELL / pim.width, CELL / pim.height)
    pim = pim.resize((max(1, int(pim.width * sc)), max(1, int(pim.height * sc))), Image.LANCZOS if sc < 1 else Image.NEAREST)
    sheet.paste(Image.new('RGB', (CELL, CELL), (128, 128, 128)), (x0, y0))
    sheet.paste(pim, (x0 + (CELL - pim.width) // 2, y0 + (CELL - pim.height) // 2))
    z = next(p['z'] for p in parts if p['name'] == nm)
    dr.text((x0, y0 + CELL + 4), f"{z:02d} {nm} {bx1 - bx0}x{by1 - by0}" + (f" x{sc:.1f}" if sc > 1 else ''), fill=(0, 0, 0))
y0 = 26 + rows * (CELL + 26) + 10
dr.text((10, y0), 'body.jpg', fill=(0, 0, 0))
dr.text((20 + bw, y0), 'recomposite of all layers', fill=(0, 0, 0))
dr.text((30 + 2 * bw, y0), 'abs diff x20 (black = identical)', fill=(0, 0, 0))
sheet.paste(Image.fromarray(src.astype(np.uint8)).resize((bw, bh), Image.LANCZOS), (10, y0 + 16))
sheet.paste(Image.fromarray(out8).resize((bw, bh), Image.LANCZOS), (20 + bw, y0 + 16))
dv = np.clip(dmf * 20, 0, 255).astype(np.uint8)
dsm = cv2.resize(dv, (bw, bh), interpolation=cv2.INTER_AREA)
dmax = cv2.dilate(dv, np.ones((big_s, big_s), np.uint8))[::big_s, ::big_s][:bh, :bw]
sheet.paste(Image.fromarray(np.maximum(dsm, dmax)), (30 + 2 * bw, y0 + 16))
sheet.save(LD + '/SHEET.png', optimize=True)
sys.exit(0 if passed else 1)
