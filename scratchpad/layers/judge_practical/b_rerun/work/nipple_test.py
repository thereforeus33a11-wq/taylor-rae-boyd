"""Shirt-impression spot test: one 3D point per nipple (and its short horizontal barbell) -> every view.
Mound occlusion: each chest mound is modelled as a sphere of radius R behind its nipple, so in profile the near
mound hides the far nipple. NOT CANON; nipple positions are estimates picked on the clothed front."""
from overlays import *

R_MOUND = 75.0      # half the mound width seen on the clothed front (~150-160 px)
BAR_HALF = 8.0      # half length of the horizontal barbell (small, ~16 px; canon gives no size)
NIP = {k: A[k]['P'] for k in ('nipple_L', 'nipple_R')}
CEN = {k: (P[0], P[1], P[2] - R_MOUND) for k, P in NIP.items()}


def ray_hits_sphere(P, th, C, R, eps=2.0):
    """Is P hidden behind sphere (C,R) for an orthographic camera at yaw th?"""
    t = np.radians(th); d = np.array([np.sin(t), 0, np.cos(t)])
    P = np.array(P, float); C = np.array(C, float)
    # ray from P toward the camera: P + s d, s > 0
    w = C - P; s = w @ d
    if s <= 0: return False
    closest = np.linalg.norm(w - s * d)
    return closest < R - eps


def nip_visible(name, th):
    other = 'nipple_R' if name == 'nipple_L' else 'nipple_L'
    P = NIP[name]
    base = A[name]['views'].get({0: 'front', 90: 'hisleft', 180: 'back', 270: 'hisright', 45: 'yaw45', 315: 'yaw315'}[th], {}).get('visible', True)
    return bool(base and not ray_hits_sphere(P, th, CEN[other], R_MOUND))


def drawn_outline_u(k, y, front_is_left):
    iv = intervals(M[k][y]); s, e = max(iv, key=lambda t: t[1] - t[0])
    return s if front_is_left else e


res = {}
for name in NIP:
    res[name] = {}
    for vk, th in YAW.items():
        P = NIP[name]
        u, v, _ = project(P, th)
        a, _, _ = project([P[0] - BAR_HALF, P[1], P[2]], th); b, _, _ = project([P[0] + BAR_HALF, P[1], P[2]], th)
        res[name][vk] = dict(spot=[round(u, 1), v], ridge_u=[round(min(a, b), 1), round(max(a, b), 1)],
                             ridge_len_px=round(abs(b - a), 1), visible=nip_visible(name, th))
# compare with the drawn chest in the two profiles
cmp = {}
for vk, near, left in (('hisleft', 'nipple_L', True), ('hisright', 'nipple_R', False)):
    y = int(NIP[near][1])
    u_out = drawn_outline_u(vk, y, left)
    ap = DRAWN[vk][near]
    cmp[vk] = dict(proxy_spot=res[near][vk]['spot'], drawn_outline_u_at_row=int(u_out),
                   spot_minus_outline=round(res[near][vk]['spot'][0] - u_out, 1),
                   drawn_chest_apex=ap, apex_row_minus_proxy_row=round(ap[1] - y, 1),
                   note='positive = inside the drawn chest outline (his-left faces image-left)' if left else 'positive = outside the drawn chest (his-right faces image-right)')
out = dict(status='NOT CANON - study numbers', nipples_3d=NIP, mound_sphere_radius=R_MOUND, barbell_half_length=BAR_HALF,
           per_view=res, profiles_vs_drawn_chest=cmp)
save_json(out, WORK + 'nipple_test.json')
print(json.dumps(out, indent=1))

# ---------------- overlay: chest crops of front / his-left / his-right + proxy 3/4 guides
def mark(im, vk, box, s):
    d = ImageDraw.Draw(im)
    for name in NIP:
        r = res[name][vk]
        u, v = r['spot']; X = (u - box[0]) * s; Y = (v - box[1]) * s
        a, b = r['ridge_u']
        col = (255, 60, 60) if r['visible'] else (150, 150, 150)
        if r['visible']:
            d.ellipse([X - 9, Y - 9, X + 9, Y + 9], outline=col, width=2)
            d.line([((a - box[0]) * s, Y), ((b - box[0]) * s, Y)], fill=(255, 255, 0), width=2)
        else:
            d.ellipse([X - 6, Y - 6, X + 6, Y + 6], outline=col, width=1)
        d.text((X + 11, Y - 14), name + ('' if r['visible'] else ' (hidden)'), fill=(255, 255, 255) if vk == 'front' else (0, 0, 0))
    if vk in cmp:
        ap = cmp[vk]['drawn_chest_apex']; X = (ap[0] - box[0]) * s; Y = (ap[1] - box[1]) * s
        d.line([(X - 8, Y - 8), (X + 8, Y + 8)], fill=(0, 255, 255), width=2); d.line([(X - 8, Y + 8), (X + 8, Y - 8)], fill=(0, 255, 255), width=2)
        d.text((X + 10, Y + 4), 'drawn chest apex', fill=(0, 120, 140))


tiles = []
for vk, box in (('front', (660, 640, 1030, 860)), ('hisleft', (560, 640, 800, 860)), ('hisright', (880, 620, 1120, 840))):
    s = 1.5
    im = img(vk).crop(box); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    mark(im, vk, box, s)
    tiles.append((vk, im))
for vk, th in (('yaw45', 45), ('yaw315', 315)):
    D = DM[vk]
    rgb = Image.fromarray(shade(D))
    cu = (res['nipple_L'][vk]['spot'][0] + res['nipple_R'][vk]['spot'][0]) / 2
    box = (int(cu - 260), 560, int(cu + 260), 900)
    s = 0.75
    im = rgb.crop(box); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    mark(im, vk, box, s)
    tiles.append((vk + ' (proxy render, guide only)', im))
Hh = max(t.height for _, t in tiles) + 34
Ww = sum(t.width for _, t in tiles) + 6 * (len(tiles) + 1)
S2 = Image.new('RGB', (Ww, Hh), 'white'); d = ImageDraw.Draw(S2); x = 6
d.text((6, 2), 'NOT CANON - shirt-impression spots from one 3D point per nipple (estimated). red circle = impression spot, yellow = barbell ridge as it projects, grey = hidden', fill=(200, 0, 0))
for n, t in tiles:
    S2.paste(t, (x, 30)); d.text((x, 18), n, fill=(0, 0, 0)); x += t.width + 6
S2.save(OV + 'nipple_impression_test.png'); print(S2.size)
