# paint_piercings.py: dimensional piercings on a COPY of the canon front. Writes paint/front_detailed.png (+ npz of the change mask).
# Never writes the canon. Usage: python3 tools/paint_piercings.py [out.png]
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from render import Torus, Capsule, rot, H2, HV, L3, shade_tube, capsule_tangent, smooth_step, grid
from common import skin, lineart, luma
from pieces_balls import stud, BLACK
from pieces_hoops import hoop, DARK_CHROME, BRIGHT_SILVER, default_gain, angdiff
from canon_masks import canon_mask, BOX
from skull import navel
BASE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
CANON = BASE + '/him/him_front_Apose.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else BASE + '/piercing_detail/paint/front_detailed.png'
assert os.path.abspath(OUT) != os.path.abspath(CANON)
canon = np.asarray(Image.open(CANON).convert('RGB')).astype(float)
cu8 = canon.astype(np.uint8)
out = canon.copy(); changed = np.zeros(canon.shape[:2], bool)
boxes = {}
FACE = (0.872, 0.784, 0.784); EAR = (0.805, 0.732, 0.722)

def grow(b, k=3): return (b[0] - k, b[1] - k, b[2] + k, b[3] + k)
def tgt(key, seed, box):
    m = canon_mask(cu8, key); lab, n = ndi.label(m); bx = BOX[key]; l = lab[int(seed[1]) - bx[1], int(seed[0]) - bx[0]]; m = lab == l
    T = np.zeros((box[3] - box[1], box[2] - box[0]), bool)
    T[bx[1] - box[1]:bx[3] - box[1], bx[0] - box[0]:bx[2] - box[0]] = m; return T
def track(name, before):
    d = np.abs(out - before).max(-1) > 0.5
    ys, xs = np.nonzero(d)
    boxes[name] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None

# ---------- #3 #4 vampire bites (black gloss, 7 px)
lip_protect = lambda sub, xx, yy: lineart(sub) | ((sub[..., 0] - sub[..., 2]) > 56)
for name, c in (('3 vamp his R', (823.7, 472.3)), ('4 vamp his L', (857.2, 469.4))):
    b0 = out.copy()
    stud(out, changed, c, 7.0, BLACK, c, 3.0, FACE, protect_fn=lip_protect,
         contact=dict(dx=0.6, dy=1.0, grow=0.45, blur=0.45, k=1.0), rk=1.0, rin=0.46, rout=0.76)
    track(name, b0)

# ---------- #2 brow barbell (black gloss, 6.8 px, vertical, seats face each other)
brow_protect = lambda sub, xx, yy: lineart(sub) | ((luma(sub) < 140) & (yy > 315.6) & (yy < 323.4))
b0 = out.copy()
stud(out, changed, (920.7, 312.6), 6.8, BLACK, (920.7, 312.6), 3.2, FACE, protect_fn=brow_protect,
     contact=dict(dx=0.6, dy=0.95, grow=0.4, blur=0.45, k=1.0), seat=dict(k=0.7, ang=90, half=60), rk=1.0, rin=0.46, rout=0.76)
stud(out, changed, (920.7, 326.2), 6.8, BLACK, (920.7, 326.2), 3.2, FACE, protect_fn=brow_protect,
     contact=dict(dx=0.6, dy=0.95, grow=0.4, blur=0.45, k=1.0), seat=dict(k=0.7, ang=-90, half=60), rk=1.0, rin=0.46, rout=0.76)
track('2 brow barbell', b0)

# ---------- #5 upper helix ball (black gloss, 8.6 px) + short silver post into the rim on its left
post = Capsule((999.0, 361.2, -1.5), (994.9, 361.7, -1.5), 0.62)
POSTPAL = dict(outline=H2('#140C0D'), core=H2('#3E373C'), shadow=H2('#6E686D'), lit=H2('#C8C3C8'), stripe=H2('#EEEBEF'),
               refl=H2('#7E686B'), abands=(20, -30, -60, -75))
def post_shade(col, vis, P, N, idx, X=None, Y=None):
    sel = idx == 1
    T = np.zeros_like(N); T[sel] = capsule_tangent(post, P[sel])
    pc, _ = shade_tube(N, T, POSTPAL)
    e = 1 - smooth_step(995.0, 996.8, P[..., 0])                 # darkens into the rim
    pc = pc * (1 - 0.8 * e[..., None]) + H2('#2A1A1A') * 0.8 * e[..., None]
    col[sel] = pc[sel]; return col
helix_protect = lambda sub, xx, yy: lineart(sub) | (yy < 355.3)
b0 = out.copy()
stud(out, changed, (1001.4, 360.2), 8.6, BLACK, (1001.4, 360.4), 4.4, EAR, extra=(post,), shade_extra=post_shade,
     protect_fn=helix_protect, fill='inpaint', contact=dict(dx=0.1, dy=1.0, grow=0.6, blur=0.5, k=1.0),
     seat=dict(k=0.7, ang=150, half=40), pal_refl=None, rk=1.0, rin=0.5, rout=0.78, spec_th=0.958) if False else None
from pieces_balls import BLACK as _B
BLACK_EAR = dict(_B); BLACK_EAR['refl'] = H2('#6A5258')
stud(out, changed, (1001.4, 360.2), 8.6, BLACK_EAR, (1001.4, 360.4), 4.4, EAR, extra=(post,), shade_extra=post_shade,
     protect_fn=helix_protect, fill='inpaint', contact=dict(dx=0.1, dy=1.0, grow=0.6, blur=0.5, k=1.0),
     seat=dict(k=0.7, ang=150, half=40), rk=1.0, rin=0.5, rout=0.78, spec_th=0.958)
track('5 helix ball', b0)

# ---------- #6 mid-helix hoop (dark chrome, edge-on ring wrapping the rim)
b0 = out.copy()
b = grow(BOX['midhelix']); T = tgt('midhelix', (997, 390), b)
from lobes import MID
from strokes import strokes_layer as _sl
col, vis, depth, N, Tt, sid = _sl(b, MID['strokes'], DARK_CHROME)
hoop(out, changed, b, dict(col=col, vis=vis, depth=depth, N=N, zbase=_sl.zbase), DARK_CHROME, T, shadow_factor=EAR, centre=MID['centre'])
track('6 mid-helix hoop', b0)

# ---------- #7 lobe hoop his L (dark chrome, thick) and #9 lobe hoop his R (mirror geometry, same light)
from strokes import strokes_layer
from lobes import LOBE_L, LOBE_R
LOBEPAL = dict(DARK_CHROME); LOBEPAL['miss'] = np.array([0x1E, 0x18, 0x1A], float)
for name, key, seed, D in (('7 lobe hoop his L', 'lobeL', (965, 430), LOBE_L), ('9 lobe hoop his R', 'lobeR', (729, 445), LOBE_R)):
    b0 = out.copy()
    b = grow(BOX[key]); T = tgt(key, seed, b); sub = canon[b[1]:b[3], b[0]:b[2]]
    occ = (skin(sub) | lineart(sub) | (luma(sub) < 90)) & ~ndi.binary_dilation(T, iterations=1)
    col, vis, depth, N, Tt, sid = strokes_layer(b, D['strokes'], LOBEPAL)
    yy_, xx_ = np.mgrid[b[1]:b[3], b[0]:b[2]] + 0.5
    extra = ((xx_ > 965.6) & (xx_ < 967.0) & (yy_ > 415.5) & (yy_ < 421.0)) if key == 'lobeL' else None
    hoop(out, changed, b, dict(col=col, vis=vis, depth=depth, N=N, zbase=strokes_layer.zbase), LOBEPAL, T, occl1x=occ, shadow_factor=EAR,
         centre=D['centre'], erase_extra1x=extra)
    track(name, b0)

# ---------- #8 rim hoop his R (dark chrome, edge-on, far-side sliver shows)
b0 = out.copy()
b = grow(BOX['rim']); T = tgt('rim', (692, 412), b)
hoop(out, changed, b, [Torus((691.6, 413.0, 0), 4.7, 2.2, rot(72, 0, -40))], DARK_CHROME, T, shadow_factor=EAR,
     gain_fn=lambda phi: default_gain(phi, dash_at=None))
track('8 rim hoop his R', b0)

# ---------- #1 septum (bright silver horseshoe, ends into the nostrils)
b = grow(BOX['septum'], 2); T = tgt('septum', (826.5, 432), b)
ys, xs = np.nonzero(T); xs = xs + b[0] + 0.5; ys = ys + b[1] + 0.5
A = np.stack([xs, ys, np.ones_like(xs)], 1); sol = np.linalg.lstsq(A, xs ** 2 + ys ** 2, rcond=None)[0]
scx, scy = sol[0] / 2, sol[1] / 2; sR = np.sqrt(sol[2] + scx ** 2 + scy ** 2)
print('septum circle fit: centre (%.2f, %.2f) R %.2f' % (scx, scy, sR))
ends = []
for ex, ey in ((826.8, 426.4), (848.0, 425.8)):
    ends.append(np.degrees(np.arctan2(ey - scy, ex - scx)))
a_right, a_left = ends[1] - 9.0, ends[0] % 360
print('septum arc', a_right, a_left)
tor = Torus((scx, scy, 0), sR, 2.65, np.eye(3), arc=(a_right, a_left))
def sep_gain(phi):
    p = np.where(phi < -90, phi + 360, phi)
    g = smooth_step(32, 72, p)                                   # full on the bottom and the left arm
    g = np.maximum(g, 0.9 * (np.abs(p - 18) < 6.5))              # one short dash on the right arm
    return g
def sep_post(col, vis, P, N, idx, X, Y):
    phi = np.degrees(np.arctan2(Y - scy, X - scx)); p = np.where(phi < -90, phi + 360, phi)
    e = np.maximum(1 - smooth_step(0, 16, p - a_right), 1 - smooth_step(0, 16, a_left - p))
    col = col * (1 - 0.85 * e[..., None]) + BRIGHT_SILVER['core'] * 0.85 * e[..., None]
    nh = N @ HV
    for a in (a_right, a_left):
        ex, ey = scx + sR * np.cos(np.radians(a)), scy + sR * np.sin(np.radians(a))
        near = np.hypot(X - ex, Y - ey) < 2.65
        pin = near & (nh > 0.93) & vis
        col[pin] = H2('#F4F2F5')
    return col
b0 = out.copy()
hoop(out, changed, b, [tor], BRIGHT_SILVER, T, gain_fn=sep_gain, centre=(scx, scy), inner_k=0.0, post_fn=sep_post,
     shadow_factor=FACE, shadow_off=(1.0, 2.0), shadow_k=0.55, depth_jump=9)
track('1 septum ring', b0)

# ---------- #10 navel barbell + skull
b0 = out.copy()
navel(out, changed, canon)
track('10 navel barbell + skull', b0)

res = np.clip(np.round(out), 0, 255).astype(np.uint8)
Image.fromarray(res).save(OUT, optimize=True)
diff = np.abs(res.astype(int) - cu8.astype(int)).max(-1) > 0
np.savez_compressed(os.path.splitext(OUT)[0] + '_diff.npz', diff=diff)
import json
json.dump(dict(boxes=boxes, septum=dict(cx=scx, cy=scy, R=sR)), open(os.path.splitext(OUT)[0] + '_boxes.json', 'w'), indent=1)
print('wrote', OUT, 'changed px', int(diff.sum()))
for k, v in boxes.items(): print(k, v)
