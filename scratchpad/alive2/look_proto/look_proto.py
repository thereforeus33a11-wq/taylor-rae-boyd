#!/usr/bin/env python3
"""Look-state prototype on COPIES (reads the live rig, writes only under alive2/look_proto/).

Renders, from his current phone rig (body.jpg + neutral face plate + irises + hair_front, composed like rig.js):
  1. nails recoloured through a mask (two demo colours + one per-hand mix),
  2. hair roots + dye fade at day 0 / 30 / 90 / 180 from a root-distance map grown from the scalp line,
  3. one garment layer removed, only if art exists under it (route A layers): it doesn't, so the panel shows the holes
     and says so.
Writes look_proto/SHEET.jpg, look_proto/renders/*.png, look_proto/root_dist.npy|png, look_proto/RESULTS.json.

usage: python3 look_proto.py LIVE_DIR SCRATCH_DIR
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from skimage.graph import MCP_Geometric

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lookmath as LM

LIVE, S = sys.argv[1], sys.argv[2]
OUT = HERE
os.makedirs(os.path.join(OUT, 'renders'), exist_ok=True)
RIG = os.path.join(LIVE, 'rig')
MASKS = os.path.join(S, 'rig_him/body/masks')
LAYERS = os.path.join(S, 'layers/A_layers2d')

def rgba(p): return Image.open(p).convert('RGBA')
def mask(p): return np.array(Image.open(p).convert('L')) > 127

# ---------------------------------------------------------------------------------------------------------------------
# 0. compose him at rest, the way rig.js composeFace does (plate -> irises clipped to *_open -> hair_front), over body.jpg
M = json.load(open(os.path.join(RIG, 'rig.json')))
px0, py0, px1, py1 = M['plate_box']
body = rgba(os.path.join(RIG, M.get('body', 'body.jpg')))
face = Image.new('RGBA', (px1 - px0, py1 - py0), (0, 0, 0, 0))
face.alpha_composite(rgba(os.path.join(RIG, 'plates/neutral.png')))
iris = Image.new('RGBA', face.size, (0, 0, 0, 0))
sz = int(round(M['iris']['size'] * M['iris']['scale']))
for k in ('L', 'R'):
    cx, cy = M['plates']['neutral']['iris'][k] if 'iris' in M['plates']['neutral'] else M['iris']['rest'][k]
    ir = rgba(os.path.join(RIG, f'iris_{k}.png')).resize((sz, sz), Image.LANCZOS)
    iris.alpha_composite(ir, (int(round(cx - sz / 2 - px0)), int(round(cy - sz / 2 - py0))))
openm = rgba(os.path.join(RIG, 'plates/neutral_open.png')).split()[3]
ia = np.array(iris); ia[..., 3] = (ia[..., 3].astype(int) * np.array(openm).astype(int) // 255).astype(np.uint8)
face.alpha_composite(Image.fromarray(ia))
face.alpha_composite(rgba(os.path.join(RIG, 'hair_front.png')))
base = body.copy(); base.alpha_composite(face, (px0, py0))
BASE = np.array(base.convert('RGB')).astype(float)
H, W = BASE.shape[:2]

# ---------------------------------------------------------------------------------------------------------------------
# 1. hair zones and the root-distance map (px along the hair from the scalp, per zone)
Z = {'white': mask(f'{MASKS}/hair_white.png'), 'black': mask(f'{MASKS}/hair_black.png'),
     'crimson': mask(f'{MASKS}/hair_crimson.png')}
Z['white'] &= ~(Z['black'] | Z['crimson'])
Z['black'] &= ~Z['crimson']

def poly(pts, step=1.0):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n + 1):
            t = i / n; out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out

# Scalp line seen from the front (hand-picked on body.jpg; DESIGN_look.md C.2). Each seed carries the hair length hidden
# between the real root and where the hair first shows (0 where scalp itself shows). Hair tips are never seeds.
SKULL = dict(cx=838, cy=352, a=150, b=148, rot=-6)          # crown y~204, chin ~501, roll 6 deg (HIM_DETAILS)
def skull_arc(x_lo, x_hi, y_lo=-1e9, y_hi=1e9):
    th = math.radians(SKULL['rot']); pts = []
    for k in range(0, 3600):
        t = math.radians(k / 10); ex, ey = SKULL['a'] * math.cos(t), SKULL['b'] * math.sin(t)
        x = SKULL['cx'] + ex * math.cos(th) - ey * math.sin(th); y = SKULL['cy'] + ex * math.sin(th) + ey * math.cos(th)
        if x_lo <= x <= x_hi and y_lo <= y <= y_hi and y < SKULL['cy']: pts.append((x, y))
    return pts
HIDDEN = 18          # px (~13 mm) of hair between a hidden root and where it first shows from the front
SEEDS = {   # name: (points, hidden px)
    'part_apex': (poly([(896, 247), (902, 243), (909, 246)]) + poly([(902, 243), (912, 222)]), 0),  # the only scalp
    'crown': (skull_arc(760, 935), HIDDEN),                                    # top hair, roots under the front layer
    'right_side': (skull_arc(0, 760, y_lo=235), HIDDEN),                       # his right side, under fringe + wisps
    'left_ear': (poly([(992, 318), (1010, 340)]), 0),                          # short hair swept back over his left ear
    'black_origin': (poly([(786, 170), (796, 166)]), 10),                      # panel comes out from under the white
    'strand_top': (poly([(937, 322), (947, 330)]), 0),                         # the long strand leaves the temple
    'lock_base': (poly([(919, 244), (925, 250)]), 14),                         # crimson lock: starts at the part apex,
}                                                                              # its red begins ~14 px along
ZONE_SEEDS = {'white': ['part_apex', 'crown', 'right_side', 'left_ear', 'strand_top'],
              'black': ['black_origin', 'crown', 'right_side'],
              'crimson': ['lock_base']}
BIG = 1e6
dist = np.full((H, W), np.inf)
for zname, zm in Z.items():
    near = ndi.binary_dilation(zm, iterations=3)
    cost = np.where(near, 1.0, BIG)
    for sname in ZONE_SEEDS[zname]:
        pts, hidden = SEEDS[sname]
        starts = sorted({(int(round(y)), int(round(x))) for (x, y) in pts
                         if 0 <= int(round(y)) < H and 0 <= int(round(x)) < W and near[int(round(y)), int(round(x))]})
        if not starts: continue
        d, _ = MCP_Geometric(cost).find_costs(starts)
        d = np.where(zm & (d < BIG / 2), d + hidden, np.inf)
        dist = np.where(zm, np.minimum(dist, d), dist)
hair_any = Z['white'] | Z['black'] | Z['crimson']
np.save(os.path.join(OUT, 'root_dist.npy'), np.where(np.isfinite(dist), dist, -1).astype(np.float32))
vis = np.zeros((H, W, 3), np.uint8)
dd = np.where(np.isfinite(dist), np.clip(dist / 140, 0, 1), 1)
vis[hair_any] = (np.stack([255 * (1 - dd), 80 + 0 * dd, 255 * dd], -1)[hair_any]).astype(np.uint8)
Image.fromarray(vis).crop((560, 50, 1100, 640)).save(os.path.join(OUT, 'root_dist_head.png'))

def render_hair(img, days):
    """days = days since each zone was last dyed (regrowth and fade both count from the dye date); a number for all
    zones, or {zone: days} when he has re-done one part (DESIGN_look.md C.5)."""
    per = days if isinstance(days, dict) else {z: days for z in Z}
    out = img.copy()
    for zname, zm in Z.items():
        dyed_days = per[zname]; r = LM.root_px(dyed_days)
        px = img[zm]
        if zname == 'white':   faded = LM.fade_white(px, dyed_days)
        elif zname == 'black': faded = LM.fade_black(px, dyed_days, np.clip((px.mean(-1) - 8) / 140, 0, 1))
        else:                  faded = LM.fade_crimson(px, dyed_days)
        root = LM.root_color(px, zname)
        d = dist[zm]
        # 1 = root (natural brown), soft over ~3 px: a fresh dye line, not a painted stripe
        w = 1 - LM.smoothstep(r - 1.5, r + 1.5, np.where(np.isfinite(d), d, 1e9)) if r > 0 else np.zeros(len(d))
        out[zm] = faded * (1 - w[:, None]) + root * w[:, None]
    # soften the zone edges 1 px into the untouched art so no seam shows
    edge = ndi.binary_dilation(hair_any, iterations=1) & ~ndi.binary_erosion(hair_any, iterations=1)
    blur = ndi.uniform_filter(out, size=(3, 3, 1))
    out[edge] = 0.5 * out[edge] + 0.5 * blur[edge]
    return np.clip(out, 0, 255)

# ---------------------------------------------------------------------------------------------------------------------
# 2. nails: route A's NAILS layer (cut from a front whose body pixels match the canon outside the head box; it lands
#    on body.jpg exactly, see RESULTS.json nails.check)
na = np.array(rgba(f'{LAYERS}/layers/18_nails.png'))[..., 3] > 0
lum = BASE.mean(-1)
nail = na & (lum < 200)                                         # leave the flattened background at the cap tips alone
interior = ndi.binary_erosion(nail, iterations=1)
w_nail = ndi.gaussian_filter(interior.astype(float), 0.6) * nail
hand_left_img = np.zeros_like(nail); hand_left_img[:, :800] = True     # image-left = HIS RIGHT hand
def render_nails(img, right_hex, left_hex, finish='gloss'):
    out = img.copy()
    for sel, hx_ in ((hand_left_img, right_hex), (~hand_left_img, left_hex)):
        if hx_ is None: continue
        m = nail & sel
        out[m] = LM.nail_recolor(img[m], w_nail[m], hx_, finish)
    return out

# ---------------------------------------------------------------------------------------------------------------------
# 3. a garment layer removed: GLOVES, using route A's stack for what lies under it
man = json.load(open(f'{LAYERS}/layers/manifest.json'))
gl = next(e for e in man['layers'] if e['name'] == 'GLOVES')
under = np.zeros((H, W, 4))
for e in sorted(man['layers'], key=lambda e: e['z']):
    if e['z'] >= gl['z'] or e['name'] == 'BG': continue
    a = np.array(rgba(f"{LAYERS}/{e['file']}")).astype(float) / 255
    under[..., :3] = a[..., :3] * a[..., 3:] + under[..., :3] * (1 - a[..., 3:])
    under[..., 3] = a[..., 3] + under[..., 3] * (1 - a[..., 3])
gm = np.array(rgba(f"{LAYERS}/{gl['file']}"))[..., 3] > 127
holes = gm & (under[..., 3] < 0.5)
removed = BASE.copy()
filled = gm & ~holes
removed[filled] = under[..., :3][filled] * 255
chk = ((np.indices((H, W)).sum(0) // 6) % 2).astype(bool)
removed[holes & chk] = [255, 0, 255]; removed[holes & ~chk] = [200, 0, 200]

# ---------------------------------------------------------------------------------------------------------------------
# renders
DAYS = [0, 30, 90, 180]
hair_r = {d: render_hair(BASE, d) for d in DAYS}
REDO = {'white': 180, 'black': 180, 'crimson': 5}        # day 180, but he re-did the crimson lock on day 175
hair_redo = render_hair(BASE, REDO)
Image.fromarray(hair_redo.astype(np.uint8)).save(os.path.join(OUT, 'renders', 'hair_day180_crimson_redone_day175.png'))
for d, im in hair_r.items():
    Image.fromarray(im.astype(np.uint8)).save(os.path.join(OUT, 'renders', f'hair_day{d:03d}.png'))
NAILS = [('as drawn: black, gloss', None, None),
         ('plum #5B335A (demo)', '#5B335A', '#5B335A'),
         ('crimson #761D21 (demo)', '#761D21', '#761D21'),
         ('per hand: R plum, L black', '#5B335A', None)]
nails_r = [render_nails(BASE, r, l) for _, r, l in NAILS]
for i, im in enumerate(nails_r):
    Image.fromarray(im.astype(np.uint8)).save(os.path.join(OUT, 'renders', f'nails_{i}.png'))
Image.fromarray(removed.astype(np.uint8)).save(os.path.join(OUT, 'renders', 'gloves_removed_holes.png'))

# ---------------------------------------------------------------------------------------------------------------------
# numbers
VIEW_SCALE = {'face': 1.87, 'bust': 1.06, 'full': 0.50}      # device px per image px (rig_him/REVIEW.md; full computed)
def first_day(device_px, view):
    return device_px / VIEW_SCALE[view] / LM.PX_PER_MM / LM.GROWTH_MM_PER_DAY
roots = {}
for d in DAYS:
    r = LM.root_px(d)
    m = hair_any & (dist < r)
    roots[d] = {'root_mm': round(d * LM.GROWTH_MM_PER_DAY, 1), 'root_px': round(r, 1),
                'hair_px_brown': int(m.sum()), 'hair_fraction_brown': round(float(m.sum() / hair_any.sum()), 3),
                'by_zone': {z: round(float((Z[z] & (dist < r)).sum() / Z[z].sum()), 3) for z in Z}}
res = {
    'scale': {'px_per_mm': round(LM.PX_PER_MM, 4), 'mm_per_day': LM.GROWTH_MM_PER_DAY,
              'px_per_day': round(LM.PX_PER_MM * LM.GROWTH_MM_PER_DAY, 3)},
    'natural_brown': {'brow_median_canon': '#1F1010', 'brow_median_rig': '#201010', 'brow_core': '#140202',
                      'ramp': ['#140202', '#1F1010', '#2B1718', '#583330']},
    'roots': roots,
    # rev 2 (mechanics): thresholds in CSS px (3 noticed / 6 obvious = 6 / 12 device px on the 2x test screen);
    # 'first_day' is the first whole day the band is at least that wide (ceil)
    'noticeable_days': {v: {'3 css px': round(first_day(6, v), 1), '6 css px': round(first_day(12, v), 1),
                            'first_day_3css': math.ceil(first_day(6, v)), 'first_day_6css': math.ceil(first_day(12, v))}
                        for v in VIEW_SCALE},
    'unreached_hair_px': int((hair_any & ~np.isfinite(dist)).sum()),
    'unreached_note': 'hair pixels the geodesic seeds never reach: they never turn brown in the prototype; the painted '
                      'root map (DESIGN_look C.2) fixes this, and the JS-vs-Python fixture must exclude them',
    'fade': LM.FADE,
    'nails': {'mask_px': int(nail.sum()), 'interior_px': int(interior.sum()),
              'check': 'route A 18_nails.png vs canon front on the opaque core: 0.0 mean diff; vs rig body.jpg the '
                       'only differences are the background flatten at the cap tips (masked out by lum<200)'},
    'gloves_removal': {'glove_px': int(gm.sum()), 'px_with_art_under': int(filled.sum()),
                       'hole_px': int(holes.sum()), 'hole_fraction': round(float(holes.sum() / gm.sum()), 3),
                       'verdict': 'not renderable: no hand/wrist art exists under the gloves'},
    'seeds': {k: {'points': len(v[0]), 'hidden_px': v[1]} for k, v in SEEDS.items()}, 'skull': SKULL,
}
json.dump(res, open(os.path.join(OUT, 'RESULTS.json'), 'w'), indent=1)

# ---------------------------------------------------------------------------------------------------------------------
# sheet
def font(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
F, FB, FS = font(22), font(30), font(17)
def crop(arr, box, scale=1.0):
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).crop(box)
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS if scale < 1 else Image.NEAREST)
HEAD = (575, 55, 1085, 615)
TILE = 0.82
TILE = 0.78
tiles_h = [crop(hair_r[d], HEAD, TILE) for d in DAYS] + [crop(hair_redo, HEAD, TILE)]
HANDR, HANDL = (215, 1120, 345, 1300), (1325, 1120, 1460, 1300)   # image-left = his right hand
def hands(arr):
    a, b = crop(arr, HANDR, 2.0), crop(arr, HANDL, 2.0)
    im = Image.new('RGB', (a.width + b.width + 10, max(a.height, b.height)), (255, 255, 255))
    im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); return im
tiles_n = [hands(a) for a in nails_r]
GL = (215, 1060, 500, 1300)
tiles_g = [crop(BASE, GL, 1.4), crop(removed, GL, 1.4)]

pad = 24
colw = max(tiles_h[0].width, tiles_n[0].width)
Wd = pad + 4 * (colw + pad)
Hd = 90 + (tiles_h[0].height + 110) + (tiles_n[0].height + 90) + (tiles_g[0].height + 150) + 40
sheet = Image.new('RGB', (Wd, Hd), (246, 244, 242))
D = ImageDraw.Draw(sheet)
D.text((pad, 20), "Taylor look-state prototype, rev 2 (slow fade; copies of the phone rig; nothing live changed). 8 Dec 2026", font=FB, fill=(20, 20, 20))
y = 80
D.text((pad, y), "1  HAIR OVER REAL TIME: brown roots (his brow brown #1F1010) grow 0.4 mm/day = %.2f px/day; dye fades "
       "(white toner, black, crimson). Drawn at his usual cut." % (LM.PX_PER_MM * 0.4), font=F, fill=(20, 20, 20))
y += 34
colh = (Wd - pad) // 5 - pad
for i, t in enumerate(tiles_h):
    x = pad + i * (colh + pad)
    sheet.paste(t, (x, y))
    if i < len(DAYS):
        d = DAYS[i]; r = roots[d]
        lab = (f"day {d}: roots {r['root_mm']:g} mm = {r['root_px']:g} px\n"
               f"{int(round(100 * r['hair_fraction_brown']))}% of hair pixels brown")
    else:
        lab = "day 180, crimson lock re-dyed day 175:\nonly that lock resets (roots + colour)"
    D.multiline_text((x, y + t.height + 6), lab, font=FS, fill=(30, 30, 30), spacing=3)
y += tiles_h[0].height + 76
D.text((pad, y), "2  NAILS: recoloured through the NAILS mask (%d px), 1 px dark rim kept, gloss tick tinted. Demo colours "
       "from his own palette; his picks are his." % nail.sum(), font=F, fill=(20, 20, 20))
y += 34
for i, ((lab, _, _), t) in enumerate(zip(NAILS, tiles_n)):
    x = pad + i * (colw + pad)
    sheet.paste(t, (x, y))
    D.text((x, y + t.height + 6), lab + "  (his right | his left)", font=FS, fill=(30, 30, 30))
y += tiles_n[0].height + 56
gr = res['gloves_removal']
D.text((pad, y), "3  ONE LAYER OFF (gloves), only if art exists under it: it doesn't. Magenta = no art under the glove "
       f"({gr['hole_px']} of {gr['glove_px']} px, {int(100 * gr['hole_fraction'])}%).", font=F, fill=(20, 20, 20))
y += 34
x = pad
for t, lab in zip(tiles_g, ['gloves on (as drawn)', 'gloves removed using the layer split: holes']):
    sheet.paste(t, (x, y)); D.text((x, y + t.height + 6), lab, font=FS, fill=(30, 30, 30)); x += t.width + pad
nd = res['noticeable_days']
D.multiline_text((x + 10, y + 10),
    "So the real render is SKIPPED: taking a garment off needs\n"
    "base-body art under it (hands, torso, legs, feet), made per\n"
    "the art plan and its gate (DESIGN_look.md D.4).\n\n"
    "When roots get noticeable on the phone (3 / 6 CSS px):\n"
    f"  face view  day {nd['face']['first_day_3css']} / day {nd['face']['first_day_6css']}\n"
    f"  bust view  day {nd['bust']['first_day_3css']} / day {nd['bust']['first_day_6css']}\n"
    f"  full view  day {nd['full']['first_day_3css']} / day {nd['full']['first_day_6css']}\n\n"
    "Dye fade (rev 2, slow): half-lives pink toner 60 d,\n"
    "crimson 75 d, black 240 d (an open question for the user).\n\n"
    "Hair length grows too (1.2 cm a month); the art keeps his usual\n"
    "cut, so the colours shown are true for hair kept at that length.",
    font=FS, fill=(30, 30, 30), spacing=6)
sheet.save(os.path.join(OUT, 'SHEET.jpg'), quality=90)
print(json.dumps({'roots': {d: roots[d]['hair_fraction_brown'] for d in DAYS}, 'gloves_holes': gr['hole_fraction'],
                  'nail_px': int(nail.sum()), 'noticeable': nd}, indent=1))
