# deliverables.py: crops_after.png (before|after x6 labelled, with 2x/1x insets), head_1x.png, head_2x.png,
# diff_mask.png + diff_report.json (proof nothing else changed), metrics.json. Reads the canon, never writes it.
import sys, os, json, hashlib; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from metrics import ball_metrics
from common import luma
BASE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
D = BASE + '/piercing_detail/paint/'
CAN = BASE + '/him/him_front_Apose.png'
B = Image.open(CAN).convert('RGB'); A = Image.open(D + 'front_detailed.png').convert('RGB')
Bn = np.asarray(B).astype(float); An = np.asarray(A).astype(float)
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
fT, fB, fS = F(22, True), F(14, True), F(13)
BG = (30, 28, 32); FG = (235, 232, 236); DIM = (170, 165, 172); ACC = (255, 196, 90)

P = [
 (1, 'Septum ring (centre)', (816, 416, 860, 450),
  ['bright silver tube: stripe down the left arm + bottom,', 'dark core, thins up the right arm to one dash;',
   'ends darken into the nostrils, pin glint on caps;', 'halo gone, soft shadow 2 px down on the philtrum']),
 (2, 'Brow barbell (his L, img-right)', (907, 300, 935, 338),
  ['2 glossy black beads 6.8 px, 13.6 px apart;', 'lit upper-left, white glint at 11 o\'clock, warm',
   'bounce at 4-7, 1-px outline; seats face each', 'other; contact shadow lower-right; halo gone']),
 (3, 'Vampire bite (his R, img-left)', (811, 456, 837, 482),
  ['7 px glossy black bead (was ~5-6):', 'lit upper-left, crisp white glint, deep',
   'lower-right, warm lip/chin bounce, seat +', 'soft contact shadow; pale halo removed']),
 (4, 'Vampire bite (his L, img-right)', (844, 453, 870, 479),
  ['same bead, same size and same light as #3', '(glint upper-left on both, not mirrored);',
   'stays clear of the lower lip', '']),
 (5, 'Upper helix ball (his L)', (988, 347, 1014, 373),
  ['8.6 px black bead, glint at 11 o\'clock,', 'ear-skin bounce at 4-7; short silver post',
   'into the rim on its left with a dark entry;', 'shadow on the ear skin only, none on the bg']),
 (6, 'Mid helix hoop (his L)', (980, 372, 1012, 402),
  ['dark-chrome tube seen edge-on: stripe on the', 'lit edge, dark core, warm reflected line;',
   'darkens at the inner end where it goes', 'through the rim; no shadow on the bg']),
 (7, 'Lobe hoop (his L)', (944, 404, 978, 448),
  ['thick dark-chrome C: stripe down the near arm,', 'core + darker far arm and inner surface,',
   'tube darkens into the lobe, entry shadow arc', 'on the lobe; strand stays in front']),
 (8, 'Rim hoop (his R, img-left)', (678, 396, 708, 428),
  ['edge-on ring that shows its curve: stripe', 'bends with the ring, dark core, the far',
   'side visible as a thin dark arc; shadow', 'on the rim skin only']),
 (9, 'Lobe hoop (his R, img-left)', (714, 428, 750, 464),
  ['matches #7 (same gauge, finish, light from', 'the upper-left): stripe down the near arm,',
   'dark inner surface in the hole, entry', 'darkening + shadow arc on the lobe']),
 (10, 'Navel barbell + skull (centre)', (796, 958, 882, 1014),
  ['skull painted over the canon (same design): deep sockets (dark top, lit lower-inner rim), brow shadow,',
   'cheekbone bumps, nose edge, 4 teeth with top glints + dark bottoms, crescent glint up-left, shadow body',
   'and warm reflected line at the lower-right; new balls (12.5 px, ball recipe); bar with a light top line', '']),
]
Z = 6
def tile(img, b):
    w, h = b[2] - b[0], b[3] - b[1]
    return img.crop(b).resize((w * Z, h * Z), Image.LANCZOS), img.crop(b), img.crop(b).resize((w * 2, h * 2), Image.LANCZOS)
W = 1640; pad = 14
rows = [[1, 2, 3], [4, 5, 6], [7, 8, 9], [10]]
cells = {}
for n, title, b, lines in P:
    tb = tile(B, b); ta = tile(A, b); cells[n] = (title, tb, ta, lines)
def cell_w(n):
    _, tb, ta, _ = cells[n]; return tb[0].width * 2 + 10 + max(tb[2].width, 40) * 2 + 24
lab_h = 16 * 4 + 28
W = max(sum(max(cell_w(n), 300) + pad for n in r) for r in rows) + pad
H = 60 + 420 + 30
for r in rows: H += max(cells[n][1][0].height for n in r) + lab_h + pad * 2
S = Image.new('RGB', (W, H + 40), BG); d = ImageDraw.Draw(S)
d.text((pad, 14), 'Taylor Rae Boyd - piercings, BEFORE | AFTER (x6 crops; insets: 2x and 1x actual size, before on top)', fill=FG, font=fT)
# overview: face at 2x before / after
ob = (668, 288, 1032, 484)
ow = (ob[2] - ob[0]); oh = (ob[3] - ob[1])
y = 56
S.paste(B.crop(ob).resize((ow * 2 * 1050 // 1456, oh * 2 * 1050 // 1456), Image.LANCZOS), (pad, y))
ov_b = B.crop(ob).resize((int(ow * 1.45), int(oh * 1.45)), Image.LANCZOS); ov_a = A.crop(ob).resize((int(ow * 1.45), int(oh * 1.45)), Image.LANCZOS)
S.paste(ov_b, (pad, y)); S.paste(ov_a, (pad + ov_b.width + 12, y))
nb = (770, 950, 906, 1022)
nv_b = B.crop(nb).resize((int((nb[2] - nb[0]) * 1.45), int((nb[3] - nb[1]) * 1.45)), Image.LANCZOS)
nv_a = A.crop(nb).resize(nv_b.size, Image.LANCZOS)
nx = pad + ov_b.width * 2 + 24
S.paste(nv_b, (nx, y)); S.paste(nv_a, (nx, y + nv_b.height + 8))
d.text((pad, y + ov_b.height + 4), 'Face at 1.45x: before (left), after (right).  Navel: before (top), after (bottom).', fill=DIM, font=fS)
d.text((nx, y + nv_b.height * 2 + 14), 'Light: key from front-above, a touch from image-left:', fill=DIM, font=fS)
d.text((nx, y + nv_b.height * 2 + 30), 'glints at 10:30-11, shadows lower-right.', fill=DIM, font=fS)
y += max(ov_b.height + 24, nv_b.height * 2 + 50) + 16
for r in rows:
    th = max(cells[n][1][0].height for n in r); x = pad
    for n in r:
        title, tb, ta, lines = cells[n]
        S.paste(tb[0], (x, y)); S.paste(ta[0], (x + tb[0].width + 6, y))
        d.rectangle((x - 1, y - 1, x + tb[0].width, y + tb[0].height), outline=(80, 78, 84))
        d.rectangle((x + tb[0].width + 5, y - 1, x + tb[0].width * 2 + 6, y + tb[0].height), outline=(255, 196, 90))
        d.text((x + 3, y + 2), 'before', fill=(255, 255, 255), font=fS); d.text((x + tb[0].width + 9, y + 2), 'after', fill=ACC, font=fS)
        ix = x + tb[0].width * 2 + 14
        S.paste(tb[2], (ix, y)); S.paste(ta[2], (ix + tb[2].width + 4, y)); d.text((ix, y + tb[2].height + 1), '2x', fill=DIM, font=fS)
        yy = y + tb[2].height + 18
        S.paste(tb[1], (ix, yy)); S.paste(ta[1], (ix + tb[1].width + 4, yy)); d.text((ix, yy + tb[1].height + 1), '1x', fill=DIM, font=fS)
        ly = y + th + 6
        d.text((x, ly), '#%d  %s' % (n, title), fill=ACC, font=fB)
        for k, s in enumerate(lines): d.text((x, ly + 20 + k * 16), s, fill=FG if k < 2 else DIM, font=fS)
        x += max(cell_w(n), 300) + pad
    y += th + lab_h + pad
d.text((pad, y), 'Canon pixels outside the 10 piece boxes are untouched (diff_mask.png, diff_report.json). Scale: canon 1664 x 2496.', fill=DIM, font=fS)
S = S.crop((0, 0, W, y + 26)); S.save(D + 'crops_after.png', optimize=True)

# head at 1x and 2x (before | after)
def pair(box, z, out, label):
    w, h = box[2] - box[0], box[3] - box[1]
    a = A.crop(box); b = B.crop(box)
    if z != 1: a = a.resize((w * z, h * z), Image.LANCZOS); b = b.resize((w * z, h * z), Image.LANCZOS)
    T = Image.new('RGB', (a.width * 2 + 10, a.height + 24), BG); dd = ImageDraw.Draw(T)
    T.paste(b, (0, 24)); T.paste(a, (a.width + 10, 24))
    dd.text((4, 4), 'BEFORE (canon) ' + label, fill=FG, font=fS); dd.text((a.width + 14, 4), 'AFTER ' + label, fill=ACC, font=fS)
    T.save(out, optimize=True)
pair((620, 150, 1060, 560), 1, D + 'head_1x.png', '1x (normal size)')
pair((664, 284, 1036, 500), 2, D + 'head_2x.png', '2x (phone face-plate scale)')

# diff proof
a8 = np.asarray(A); b8 = np.asarray(B)
diff = np.abs(a8.astype(int) - b8.astype(int)).max(-1) > 0
bx = json.load(open(D + 'front_detailed_boxes.json'))['boxes']
union = np.zeros(diff.shape, bool)
for k, v in bx.items(): union[v[1]:v[3], v[0]:v[2]] = True
outside = int((diff & ~union).sum())
lab, n = ndi.label(diff, np.ones((3, 3)))
M = Image.fromarray((diff * 255).astype(np.uint8)).convert('RGB'); dm = ImageDraw.Draw(M)
for k, v in bx.items():
    dm.rectangle((v[0] - 3, v[1] - 3, v[2] + 2, v[3] + 2), outline=(255, 60, 60)); dm.text((v[2] + 5, v[1] - 6), k.split()[0], fill=(255, 196, 90), font=fS)
M.save(D + 'diff_mask.png', optimize=True)
md5 = hashlib.md5(open(CAN, 'rb').read()).hexdigest()
per = {k: dict(box=v, changed_px=int(diff[v[1]:v[3], v[0]:v[2]].sum())) for k, v in bx.items()}
rep = dict(canon=CAN, canon_md5=md5, size=list(a8.shape[1::-1]), changed_px_total=int(diff.sum()),
           changed_px_outside_piece_boxes=outside, connected_changed_regions=int(n), pieces=per,
           note='boxes are [x0, y0, x1, y1) in canon px; every changed pixel lies inside one of them')
json.dump(rep, open(D + 'diff_report.json', 'w'), indent=1)
print('diff total', diff.sum(), 'outside boxes', outside, 'canon md5', md5)

# metrics (spec section 5)
met = {}
for name, c, dd_ in (('3 vamp his R', (823.7, 472.3), 7.0), ('4 vamp his L', (857.2, 469.4), 7.0),
                     ('2 brow top', (920.7, 312.6), 6.8), ('2 brow bottom', (920.7, 326.2), 6.8)):
    met[name] = dict(before=ball_metrics(Bn, c, dd_), after=ball_metrics(An, c, dd_))
def prof(img, p0, p1, n=None):
    p0 = np.array(p0, float); p1 = np.array(p1, float); L = luma(img)
    k = int(np.ceil(np.linalg.norm(p1 - p0))) + 1
    pts = [p0 + (p1 - p0) * t for t in np.linspace(0, 1, k)]
    return [int(round(ndi.map_coordinates(L, [[q[1] - 0.5], [q[0] - 0.5]], order=1)[0])) for q in pts]
profiles = {'1 septum, left arm, left->right at y 432': ((821, 432), (832, 432)),
            '7 lobe his L, near arm, left->right at y 421': ((955, 421), (967, 421)),
            '9 lobe his R, near arm, left->right at y 443': ((723, 443), (734, 443)),
            '6 mid-helix, across the bar (upper-right -> lower-left)': ((999.0, 383.5), (993.0, 391.0)),
            '8 rim hoop, across the band': ((694.5, 406.5), (688.0, 419.0))}
met['tube_profiles_luma'] = {k: dict(before=prof(Bn, *v), after=prof(An, *v)) for k, v in profiles.items()}
json.dump(met, open(D + 'metrics.json', 'w'), indent=1, default=lambda o: float(o))
for k, v in met.items():
    if k != 'tube_profiles_luma': print(k, 'after', v['after'])
for k, v in met['tube_profiles_luma'].items(): print(k, '\n   before', v['before'], '\n   after ', v['after'])
