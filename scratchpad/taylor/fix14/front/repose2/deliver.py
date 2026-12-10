import numpy as np, sys, json
from PIL import Image, ImageDraw
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
FR = RP + '../'; T = RP + '../../../'
ld = lambda p: Image.open(p).convert('RGB')
C14, B14 = ld(FR + 'clothed_v14.png'), ld(FR + 'bare_v14.png')
C14a, B14a = ld(FR + 'clothed_v14a.png'), ld(FR + 'bare_v14a.png')
C13, B13 = ld(T + 'fix13/front/clothed_v13.png'), ld(T + 'fix13/front/bare_v13.png')
def lab(im, t):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 8 * len(t) + 10, 18], fill='white'); d.text((5, 3), t, fill='black'); return im
def strip(ims, labels, sc, gap=10):
    ims = [lab(i.resize((int(i.width * sc), int(i.height * sc)), Image.LANCZOS), l) for i, l in zip(ims, labels)]
    o = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims)), 'white')
    x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + gap
    return o
strip([C13, C14a, C14], ['v13', 'v14a', 'v14'], 0.4).save(FR + 'compare_clothed_v13_v14.png')
strip([B13, B14a, B14], ['v13', 'v14a', 'v14'], 0.4).save(FR + 'compare_bare_v13_v14.png')
# detail crops v14a vs v14 (1x)
boxes = [('neck', (620, 300, 1000, 520)), ('hand her-right', (360, 960, 620, 1330)), ('hand her-left', (980, 960, 1240, 1330)),
         ('groin', (600, 900, 1000, 1240)), ('armpit', (880, 520, 1060, 720)), ('feet', (560, 2250, 1060, 2440))]
rows = []
for name, b in boxes:
    rows.append(strip([C14a.crop(b), C14.crop(b), B14a.crop(b), B14.crop(b)],
                      [name + ' clothed v14a', 'clothed v14', 'bare v14a', 'bare v14'], 1.0))
Wd = max(r.width for r in rows); o = Image.new('RGB', (Wd, sum(r.height + 12 for r in rows)), 'white'); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height + 12
o.save(FR + 'compare_details_v14a_v14.png')
# regression diff maps vs v14a
for nm, a, b in (('clothed', C14a, C14), ('bare', B14a, B14)):
    d = np.abs(np.asarray(a, int) - np.asarray(b, int)).max(2)
    hm = np.zeros(d.shape + (3,), np.uint8)
    g = (np.asarray(b).mean(2) * 0.35).astype(np.uint8)
    hm[..., 0] = g; hm[..., 1] = g; hm[..., 2] = g
    hm[d > 6] = (255, 40, 40); hm[(d > 2) & (d <= 6)] = (255, 200, 0)
    Image.fromarray(hm).resize((848, 1264), Image.NEAREST).save(FR + 'regression_diffmap_%s_v14.png' % nm)
# pose check
def first_last(mask):
    ys = np.nonzero(mask.any(1))[0]; return (int(ys.min()), int(ys.max())) if len(ys) else (None, None)
A = np.asarray(C14).astype(int)
glove = (A[..., 0] > 100) & (A[..., 1] < 95) & (A[..., 2] < 95) & (A[..., 0] - A[..., 1] > 50)
win = np.zeros(glove.shape, bool); win[980:1350, 360:620] = True; win[980:1350, 980:1240] = True
cuff_top = first_last(glove & win)[0]
ha = np.maximum(np.load(RP + 'gen/hand_alpha_L_C.npy').astype(float), np.load(RP + 'gen/hand_alpha_R_C.npy').astype(float))
fingertips = first_last(ha > 0.5)[1]
bg = np.abs(A - 201).max(2) > 14
body = bg.copy(); body[:, :300] = False; body[:, 1400:] = False
crown, sole = first_last(body)
Bb = np.asarray(B14).astype(int); crotch = None
for y in range(1120, 1300):
    if np.abs(Bb[y, 794:806] - 201).max() < 14: crotch = y; break
guides = [(crown, (200, 0, 0), 'crown'), (cuff_top, (0, 0, 220), 'cuff top'), (crotch, (0, 140, 0), 'crotch'),
          (fingertips, (0, 120, 160), 'fingertips'), (sole, (200, 0, 0), 'sole')]
json.dump({k: v for v, _, k in guides}, open(RP + 'gen/pose_guides.json', 'w'))
def panel(im, sc=0.36):
    im = im.crop((150, 0, 1546, 2440)); return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
def prow(ims, labels, sc=0.36):
    ps = [panel(i, sc) for i in ims]
    Wp = sum(p.width for p in ps) + 10 * (len(ps) - 1) + 90; Hp = ps[0].height + 30
    o = Image.new('RGB', (Wp, Hp), 'white'); d = ImageDraw.Draw(o); x = 90
    for p, l in zip(ps, labels):
        o.paste(p, (x, 30)); d.text((x + 8, 8), l, fill=(0, 0, 0)); x += p.width + 10
    for y, c, n in guides:
        if y is None: continue
        yy = 30 + int(round(y * sc)); d.line([(80, yy), (Wp, yy)], fill=c, width=1); d.text((2, yy - 6), n, fill=c)
    # body midline on the front panel
    xm = 90 + int(round((800 - 150) * sc)); d.line([(xm, 30), (xm, Hp)], fill=(255, 0, 255), width=1)
    return o
r1 = prow([C14, ld(RP + 'in/back_m_c.png'), ld(RP + 'in/herleft_c.png')], ['FRONT clothed v14 (magenta: x=800)', 'BACK clothed v14a, mirrored', 'HERLEFT clothed v13'])
r2 = prow([B14, ld(RP + 'in/back_m_b.png'), ld(RP + 'in/herleft_b.png')], ['FRONT bare v14', 'BACK bare v14a, mirrored', 'HERLEFT bare v13'])
o = Image.new('RGB', (max(r1.width, r2.width), r1.height + r2.height + 12), 'white'); o.paste(r1, (0, 0)); o.paste(r2, (0, r1.height + 12))
o.save(FR + 'pose_check.png')
print(guides)
