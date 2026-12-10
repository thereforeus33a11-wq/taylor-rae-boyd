import math
from PIL import Image, ImageDraw, ImageFont
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_three_quarter/sheet6_predicted_front_profile.png'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F = lambda s, b=False: ImageFont.truetype(FB if b else FR, s)
K = 1.7  # display px per 333-scale px
W, H = 1620, 760
S = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(S)
d.text((20, 12), 'What a true front and a true profile would show: schematic from the measured ranges (1 HH = 333 px, drawn at 1.7x). Not art.', font=F(19, True), fill=(20, 20, 20))
d.text((20, 42), 'Thick lines = mid values. Grey bars = measured range (A and 7570699c). Origin = nipple centre. Levels in 333-scale px below the nipple.', font=F(15), fill=(40, 40, 40))

# ---------------- front (her left breast = image-right, mirrored for her right)
ox, oy = 330, 260   # midline x, nipple y on the sheet
def P(x, y): return (ox + x * K, oy + y * K)
INK = (30, 20, 20); RED = (200, 40, 40); SKIN = (232, 170, 140); SHIRT = (238, 238, 240)
# shirt above hem, skin below
d.rectangle([P(-175, -70), P(175, 110)], fill=SKIN)
hem_top = lambda x: 19 + (6 if abs(x) < 8 else 6 * max(0, 1 - (abs(x) - 8) / 20)) * (abs(x) < 28) + max(0, abs(x) - 100) * 0.5
def hem_y_top(x):
    ax = abs(x)
    dip = 6 * max(0.0, 1 - ax / 27.0)
    side = 0.5 * max(0.0, ax - 100)
    return 19 + dip + side
poly_top = [P(x, hem_y_top(x)) for x in range(-170, 171, 2)]
d.polygon([P(-175, -70)] + poly_top + [P(175, -70)], fill=SHIRT)
band_t = 11
d.line(poly_top, fill=INK, width=4)
d.line([P(x, hem_y_top(x) + band_t) for x in range(-170, 171, 2)], fill=INK, width=4)
for x in range(-170, 171, 2):
    d.line([P(x, hem_y_top(x) + 1.5), P(x, hem_y_top(x) + band_t - 1.5)], fill=RED, width=4)
# under-curves (U lune): medial end at x=27.5 on the hem bottom, lowest at nipple x 89 depth 64, lateral end x 130 on the hem bottom
def lune(sgn):
    pts = []
    xm, xl, xn, low = 27.5, 130.0, 89.0, 64.0
    for t in range(0, 101):
        u = t / 100
        if u <= 0.5:
            x = xm + (xn - xm) * (u / 0.5)
            y0 = hem_y_top(x) + band_t
            s = math.sin(math.pi / 2 * (u / 0.5))
            y = y0 + (low - y0) * s ** 0.8
        else:
            x = xn + (xl - xn) * ((u - 0.5) / 0.5)
            y0 = hem_y_top(x) + band_t
            s = math.cos(math.pi / 2 * ((u - 0.5) / 0.5))
            y = y0 + (low - y0) * s ** 0.8
        pts.append(P(sgn * x, y))
    return pts
for sgn in (-1, 1):
    d.line(lune(sgn), fill=INK, width=6, joint='curve')
    # bumps
    for bx, by, w, h in ((89, 0, 25, 20), (89 - 24, 5, 11.5, 11), (89 + 24, 5, 11.5, 11)):
        cx, cy = P(sgn * bx, by)
        d.ellipse([cx - w * K / 2, cy - h * K / 2, cx + w * K / 2, cy + h * K / 2], outline=INK, width=3)
d.line([P(0, -70), P(0, 110)], fill=(0, 170, 50), width=2)
# level lines + labels on the right
lv = [(0, 'nipple centre 0', (220, 30, 30)), (19, 'hem top +19 (15-23)', (0, 160, 200)), (30, 'hem bottom +30 (26-35)', (40, 80, 230)),
      (64, 'lowest crease +64 (51-78)', (200, 0, 180))]
for y, t, c in lv:
    d.line([P(178, y), P(195, y)], fill=c, width=3)
    d.text((P(198, y)[0], P(198, y)[1] - 9), t, font=F(15, True), fill=c)
# range bars
def rbar(x, y0, y1):
    d.line([P(x, y0), P(x, y1)], fill=(150, 150, 150), width=6)
rbar(160, 15, 23); rbar(166, 26, 35); rbar(172, 51, 78)
# horizontal dims
def dim(y, x0, x1, t):
    a, b = P(x0, y), P(x1, y)
    d.line([a, b], fill=(20, 20, 20), width=2)
    for p in (a, b): d.line([(p[0], p[1] - 7), (p[0], p[1] + 7)], fill=(20, 20, 20), width=2)
    d.text(((a[0] + b[0]) / 2, a[1] + 8), t, font=F(14, True), fill=(20, 20, 20), anchor='mt')
dim(92, -27.5, 27.5, 'gap 53-59')
dim(-40, 0, 89, 'nipple 89 from midline')
dim(104, 27.5, 130, 'lune chord 100-125')
d.text((P(-175, -70)[0], P(-175, -70)[1] - 26), 'TRUE FRONT (from 7570699c spacing, A for depth)', font=F(17, True), fill=(20, 20, 20))
ty = P(0, 112)[1] + 40
for t in ['- under-curve: inked U, steep medial side (45-60 deg), lowest point under the nipple,',
          '  2-4 px dark brown ink (1.6-3.3 px at 333), tapering at both ends',
          '- hem: straight bridge, 4-9 px centre dip, flat over the breasts, dropping toward the sides',
          '- bumps: three per breast, 3-12 px above the hem top, balls +-23-25 and 2-9 px lower',
          '- logo bottom at the top of her left nipple bump; 9 px pale band under the hem on the',
          '  breasts only; underboob in the tan family with a light blob and a core shadow']:
    d.text((20, ty), t, font=F(15), fill=(20, 20, 20)); ty += 22

# ---------------- profile (her left side, facing image-left)
px0, py0 = 1080, 260  # apex = nipple
def Q(x, y): return (px0 + x * K, py0 + y * K)
Pj = 55   # projection, mid of 43-70
wall = Pj
# chest wall line (approx vertical, slight forward lean above)
d.rectangle([Q(-30, -95), Q(wall + 70, 110)], fill=(246, 246, 244))
# body fill behind the contour
contour = []
# upper slope: from (wall-8, -48) nearly straight to the apex (0,0)
for t in range(0, 21):
    u = t / 20; contour.append((wall - 8 - (wall - 8) * u, -48 + 48 * u + 3 * math.sin(math.pi * u)))
# lower pole: convex from the apex to the fold (wall, 74)
for t in range(1, 41):
    u = t / 40; ang = math.pi / 2 * u
    contour.append((wall * (1 - math.cos(ang)) ** 1.0 * 1.0, 74 * math.sin(ang) ** 0.9))
body = [Q(wall + 70, -95), Q(wall - 8, -95)] + [Q(x, y) for x, y in contour] + [Q(wall, 110), Q(wall + 70, 110)]
d.polygon(body, fill=SKIN)
# shirt over the upper part down to the hem
def front_x(y):
    best = None
    for x, yy in contour:
        if best is None or abs(yy - y) < abs(best[1] - y): best = (x, yy)
    return best[0]
ht, hb = 19, 30
shirt = [Q(wall + 70, -95), Q(wall - 8, -95)] + [Q(x, y) for x, y in contour if y <= ht] + [Q(front_x(ht) + 1, ht), Q(wall + 70, ht + 12)]
d.polygon(shirt, fill=SHIRT)
d.line([Q(x, y) for x, y in contour], fill=INK, width=5, joint='curve')
# hem band running back and slightly down
d.polygon([Q(front_x(ht) + 1, ht), Q(wall + 70, ht + 12), Q(wall + 70, hb + 12), Q(front_x(hb) + 1, hb)], fill=RED, outline=INK)
d.line([Q(wall, -95), Q(wall, 110)], fill=(150, 150, 150), width=2)
d.text((Q(wall + 4, -92)[0], Q(wall + 4, -92)[1]), 'chest wall', font=F(13), fill=(90, 90, 90))
# nipple bump on the apex
cx, cy = Q(-2, 0); d.ellipse([cx - 14, cy - 18, cx + 8, cy + 18], outline=INK, width=3)
for y, t, c in [(0, 'apex = nipple', (220, 30, 30)), (-48, 'upper slope starts ~33-50 above', (90, 90, 90)), (ht, 'hem top +13-23 at the front', (0, 160, 200)),
                (74, 'fold +70-78', (200, 0, 180))]:
    d.line([Q(wall + 72, y), Q(wall + 82, y)], fill=c, width=3)
    d.text((Q(wall + 85, y)[0], Q(wall + 85, y)[1] - 9), t, font=F(14, True), fill=c)
a, b = Q(0, 95), Q(wall, 95)
d.line([a, b], fill=(20, 20, 20), width=2)
for p in (a, b): d.line([(p[0], p[1] - 7), (p[0], p[1] + 7)], fill=(20, 20, 20), width=2)
d.text(((a[0] + b[0]) / 2, a[1] + 8), 'projection 43-70 (mid 55)', font=F(14, True), fill=(20, 20, 20), anchor='mt')
d.text((960, Q(-30, -95)[1] - 26), 'TRUE PROFILE (her left, low-medium confidence)', font=F(17, True), fill=(20, 20, 20))
ty = Q(0, 112)[1] + 40
for t in ['- no original in this group is a profile; from A\'s far silhouette',
          '  (turned ~18 deg) and the turn model',
          '- apex at nipple level; nearly straight upper slope;',
          '  full convex lower pole tucking back to the fold',
          '- hem front end 5-7 px behind the apex line,',
          '  bare lower pole below it ~42-44 px tall',
          '- our side: projection 43, nipple-fold 70, hem top +24:',
          '  inside the ranges, projection at the low end']:
    d.text((960, ty), t, font=F(15), fill=(20, 20, 20)); ty += 22
S.save(OUT)
print('ok')
