"""G1 landmark measurement of the four frozen v14 views (bare + clothed). Read-only on the inputs.

Re-measures the automatable landmarks, holds the hand-read ones (read on the zoomed crops in crops/), and writes
  landmarks_v14.json, landmarks_v14.csv, sheet_bare_aligned.png (+ _half), sheet_clothed_aligned.png (+ _half).
Every y is in the view's own pixels; h = sole_y - y (height above the bare sole); HH = crown-to-chin of that view.
"""
import json
import csv
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/views/'
VIEWS = ['front', 'back', 'herleft', 'herright']


def load(v, k='bare', mode='RGB'):
    return np.asarray(Image.open(f'{B}{v}/{k}_v14clean.png').convert(mode)).astype(int)


# ---------- automated measurements ----------
def sole(v):
    """last row (bottom 150 rows) with >= 25 outline-ink px (L < bg - 60): bottom edge of the bare sole outline"""
    a = load(v, mode='L')
    bg = a[-5, 5]
    for y in range(a.shape[0] - 1, a.shape[0] - 150, -1):
        if (a[y] < bg - 60).sum() >= 25:
            return y


def crown(v, xs, y_start):
    """top (outer) edge of the hair outline, ahoge excluded by the column range / start row"""
    a = load(v, mode='L')
    tops = []
    for x in xs:
        idx = np.where(a[y_start:200, x] < 110)[0]
        if len(idx):
            tops.append(y_start + idx[0])
    return int(min(tops))


def irises(v, box):
    a = load(v)
    x0, y0, x1, y1 = box
    s = a[y0:y1, x0:x1]
    R, G, Bc = s[..., 0], s[..., 1], s[..., 2]
    m = (((G - R) > 60) & ((Bc - R) > 50)).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in sorted(cnts, key=cv2.contourArea, reverse=True)[:2]:
        if cv2.contourArea(c) < 100:
            continue
        f = np.zeros_like(m)
        cv2.drawContours(f, [c], -1, 255, -1)
        yy, xx = np.nonzero(f)
        out.append((round(xx.mean() + x0, 1), round(yy.mean() + y0, 1)))
    return out


def navel_front():
    """front cavity: the dark run (L < local base - 12) in two columns either side of the jewellery; centre of the runs"""
    L = load('front', mode='L')
    base = np.median(L[805:885, 775:780])
    cs = []
    for x in (792, 814):
        d = np.where(L[805:885, x] < base - 12)[0]
        cs.append((805 + d.min() + 805 + d.max()) / 2)
    return round(float(np.mean(cs)), 1), cs


def navel_profile():
    """profile notch: rows where the skin front contour is deepest (gem rows excluded)"""
    a = load('herleft')
    R, Bc = a[..., 0], a[..., 2]
    skin = (R - Bc > 40) & (R > 150)
    xs = {}
    for y in range(865, 895):
        xs[y] = 600 + np.where(skin[y, 600:760])[0].min()
    deep = max(xs.values())
    rows = [y for y, x in xs.items() if x == deep]
    return (min(rows) + max(rows)) / 2


def fold_back():
    """back gluteal fold: lowest centre of the fold ink across the cheeks"""
    L = load('back', mode='L')
    best = 0
    for x in list(range(670, 790, 5)) + list(range(880, 990, 5)):
        idx = np.where(L[1215:1285, x] < 90)[0]
        if len(idx):
            best = max(best, 1215 + (idx.min() + idx.max()) / 2)
    return best


def patella_profile():
    """profile patella: centre of the forward bulge of the knee front contour against the chord 1520-1780"""
    L = load('herleft', mode='L')
    fc = lambda y: 650 + np.where(L[y, 650:1000] < 80)[0].min()
    ya, yb = 1520, 1780
    xa, xb = fc(ya), fc(yb)
    dev = [(y, xa + (y - ya) * (xb - xa) / (yb - ya) - fc(y)) for y in range(ya, yb + 1, 5)]
    pos = [y for y, d in dev if d > 1.0]
    return (min(pos) + max(pos)) / 2, max(dev, key=lambda t: t[1])


# ---------- measure ----------
S = {v: sole(v) for v in VIEWS}
C = {'front': crown('front', range(800, 880, 5), 60), 'back': crown('back', range(835, 860, 5), 70),
     'herleft': crown('herleft', range(800, 880, 5), 60), 'herright': crown('herright', range(785, 860, 5), 60)}
IR = {'front': irises('front', (650, 220, 980, 320)), 'herleft': irises('herleft', (600, 200, 900, 340)),
      'herright': irises('herright', (760, 200, 1080, 340))}
NF, NFc = navel_front()
NP = navel_profile()
FB = fold_back()
PP, PPmax = patella_profile()

eye_f = round(float(np.mean([p[1] for p in IR['front']])), 1)
eye_p = IR['herleft'][0][1]

# y values; None = not visible in that view. (value, method, confidence)
LM = {
    'crown': {
        'front': (C['front'], 'top edge of hair outline at the head top, ahoge excluded (auto)', 'high'),
        'back': (C['back'], 'same (auto); ahoge root at x 820-830 excluded', 'high'),
        'herleft': (C['herleft'], 'same (auto)', 'high'),
        'herright': (C['herright'], 'same (auto)', 'high')},
    'eye line': {
        'front': (eye_f, f'mean of the two iris centroids {IR["front"]} (auto); the v14 head is rolled ~4.5 deg', 'high'),
        'back': (None, 'not visible', '-'),
        'herleft': (eye_p, 'iris centroid (auto)', 'high'),
        'herright': (IR['herright'][0][1], 'iris centroid (auto)', 'high')},
    'chin': {
        'front': (408, 'face-skin bottom 406 at x 805-810 + 2 px line; the black wedge below (to 420) is neck shadow (hand)', 'med (+-3)'),
        'back': (None, 'hidden by hair', '-'),
        'herleft': (425, 'bottom edge of the chin line at x 747-752 (skin bottom 423) (hand)', 'high'),
        'herright': (425, 'mirror of herleft (checked)', 'high')},
    'shoulder': {
        'front': (437.5, 'top edge of the shoulder outline over the acromion, x 612-636 / 958-994 (hand+scan)', 'med (+-4)'),
        'back': (440, 'top edge of shoulder outline where it meets the hair, x 666-702 / 1006-1018: 438-446 (hand+scan)', 'med (+-5)'),
        'herleft': (451, 'top edge of the deltoid dome, x 880-910 (hair strands cross it) (hand+scan)', 'med (+-4)'),
        'herright': (451, 'mirror of herleft', 'med (+-4)')},
    'nipples': {
        'front': (578.5, 'nipple core centres 579 / 579, areola centres 578 (measure_nipples.py)', 'high'),
        'back': (None, 'not visible', '-'),
        'herleft': (575.5, 'centre of the nipple bump on the contour, 569-582; apex rows 574-576 (scan)', 'high'),
        'herright': (575.5, 'mirror of herleft', 'high')},
    'navel': {
        'front': (NF, f'centre of the cavity shading, runs centred {NFc} (auto); ball 823 and gem 855 ignored', 'high (+-3)'),
        'back': (None, 'not visible', '-'),
        'herleft': (NP, 'centre of the deepest part of the contour notch, 881-895 (auto); ball 880, gem 898', 'high'),
        'herright': (NP, 'mirror of herleft (checked)', 'high')},
    'waistband CF (clothed)': {
        'front': (1035, 'top of the shorts at x 790-810: ink edge 1034, denim 1036 (wtop.py)', 'high'),
        'back': (None, '-', '-'),
        'herleft': (1074, 'top of the shorts at the front contour, x 669 (hand)', 'high'),
        'herright': (1074, 'mirror', 'high')},
    'waistband side (clothed)': {
        'front': (1000, 'waistband top where it meets the hip outline: 997-1000 (x 597) / 1001-1003 (x 1013) (hand)', 'med (+-3)'),
        'back': (979, 'waistband top where it meets the hip outline: 981 (x 631) / 977 (x 1022) (hand)', 'med (+-3)'),
        'herleft': (989, 'waistband top at mid-depth x 800 (wtop.py)', 'high'),
        'herright': (989, 'mirror (x 863)', 'high')},
    'waistband CB (clothed)': {
        'front': (None, '-', '-'),
        'back': (946, 'top of the shorts at x 760-900: ink edge 945-948, denim 947-951 (wtop.py)', 'high'),
        'herleft': (993, 'top of the shorts at the rear contour, x 933 (hand)', 'high'),
        'herright': (993, 'mirror', 'high')},
    'crotch': {
        'front': (1173, 'apex of the thigh gap (inner-thigh outlines meet), x 799 (hand)', 'high'),
        'back': (1229, 'apex of the thigh gap under the buttocks, x 827 (hand)', 'high'),
        'herleft': (None, 'not visible in a strict profile', '-'),
        'herright': (None, 'not visible', '-')},
    'gluteal fold': {
        'front': (None, 'not visible', '-'),
        'back': (FB, 'lowest centre of the fold ink at the cheek centres, x ~730 / ~930 (auto)', 'high'),
        'herleft': (1298, 'kink where the rear under-curve meets the thigh contour, x 965 (hand)', 'high'),
        'herright': (1298, 'mirror', 'high')},
    'knee': {
        'front': (1650, 'patella centre, her right knee (no band-aid): lit shield 1612-1688, bottom point 1688-1690; left knee bottom 1685 (hand)', 'med (+-10)'),
        'back': (1682, 'patella not drawn: popliteal crease apex 1692 (both knees 1688-1693) minus the profile crease-to-patella offset (1690-1680 = 10 px) (hand)', 'med (+-10)'),
        'herleft': (PP, f'centre of the forward bulge of the knee front contour (1620-1745) (auto); band-aid centre 1652 ignored', 'med (+-8)'),
        'herright': (PP, 'same bulge, no band-aid (auto, mirror)', 'med (+-8)')},
    'ankle': {
        'front': (2252, 'malleolus: widest local bulge of the ankle silhouette 2234-2270 (scan)', 'low-med (+-10)'),
        'back': (2279, 'malleolus: widest local bulge 2270-2288 above the heel flare (scan)', 'med (+-6)'),
        'herleft': (2268, 'lateral malleolus bump bounded by the drawn crease 2232-2305 (hand)', 'med (+-10)'),
        'herright': (2268, 'mirror', 'med (+-10)')},
    'ground (bare sole)': {v: (S[v], 'bottom edge of the bare sole outline (auto: last row with >= 25 ink px)', 'high') for v in VIEWS},
}
EXTRA = {  # clothed-only and secondary items (y)
    'ground (flip-flop bottom, clothed)': {'front': 2415, 'back': 2436, 'herleft': 2402, 'herright': 2402},
    'sleeve band bottom, outer arm (clothed)': {'front': 560, 'back': 586, 'herleft': 561, 'herright': 561},
    'sleeve tan line, outer arm (bare)': {'front': 580, 'back': 603, 'herleft': 576, 'herright': 576},
    'crop hem lower edge at CF (clothed)': {'front': 615, 'back': None, 'herleft': 614, 'herright': 614},
    'leg opening, cuff tips / front of thigh (clothed)': {'front': 1172, 'back': None, 'herleft': 1195, 'herright': 1195},
    'leg opening at the hip outline (clothed)': {'front': 1144, 'back': 1077, 'herleft': None, 'herright': None},
    'rear hem at cheek centre / rear contour (clothed)': {'front': None, 'back': 1131, 'herleft': 1150, 'herright': 1150},
    'popliteal crease (bare)': {'front': None, 'back': 1692, 'herleft': 1690, 'herright': 1690},
    'band-aid centre (bare, NOT the knee)': {'front': 1637, 'back': None, 'herleft': 1652, 'herright': None},
    'narrowest ankle (bare)': {'front': 2174, 'back': 2219, 'herleft': 2184, 'herright': 2184},
}
SPEC = {'crown': 110, 'eye line': 283, 'chin': 430, 'shoulder': 110 + 1.20 * 320, 'navel': 887,
        'waistband CF (clothed)': 1060, 'waistband side (clothed)': 1032, 'crotch': 1223, 'knee': 1684,
        'ankle': 2267, 'ground (bare sole)': 2382}
SPEC_SOLE, SPEC_HH = 2382, 320

HH = {v: LM['chin'][v][0] - LM['crown'][v][0] for v in ('front', 'herleft', 'herright')}
HH['back'] = round((HH['front'] + HH['herleft']) / 2, 1)  # back chin hidden: assumed mean of front and profile

rows = []
res = {'sole': S, 'HH': HH, 'HH_note': 'back HH assumed = mean of front and profile (no chin visible)', 'landmarks': {},
       'extra': {}, 'spec': {k: {'y': v, 'h': SPEC_SOLE - v, 'HH': round((SPEC_SOLE - v) / SPEC_HH, 2)} for k, v in SPEC.items()}}
for name, d in LM.items():
    res['landmarks'][name] = {}
    for v in VIEWS:
        y, meth, conf = d[v]
        if y is None:
            res['landmarks'][name][v] = None
            rows.append([name, v, '', '', '', meth, conf])
            continue
        h = S[v] - y
        rec = {'y': y, 'h': round(h, 1), 'h_HH': round(h / HH[v], 2), 'below_crown_HH': round((y - LM['crown'][v][0]) / HH[v], 2),
               'method': meth, 'confidence': conf}
        res['landmarks'][name][v] = rec
        rows.append([name, v, y, round(h, 1), rec['h_HH'], meth, conf])
for name, d in EXTRA.items():
    res['extra'][name] = {v: (None if d[v] is None else {'y': d[v], 'h': S[v] - d[v]}) for v in VIEWS}
res['checks'] = {'irises': IR, 'patella_profile_max_bulge': PPmax}

json.dump(res, open(OUT + 'landmarks_v14.json', 'w'), indent=1, default=float)
with open(OUT + 'landmarks_v14.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['landmark', 'view', 'y', 'h_above_bare_sole', 'h_in_HH', 'method', 'confidence'])
    w.writerows(rows)
    for k, v in SPEC.items():
        w.writerow([k, 'spec canvas', v, SPEC_SOLE - v, round((SPEC_SOLE - v) / SPEC_HH, 2), 'taylor_spec.md §1 (HH 320, sole 2382)', ''])

# ---------- aligned sheets ----------
COL = {'crown': (220, 0, 0), 'eye line': (0, 150, 150), 'chin': (230, 110, 0), 'shoulder': (150, 90, 0),
       'nipples': (210, 0, 160), 'navel': (0, 0, 230), 'waistband CF (clothed)': (0, 130, 0),
       'waistband side (clothed)': (90, 170, 0), 'waistband CB (clothed)': (0, 90, 60), 'crotch': (140, 0, 220),
       'gluteal fold': (200, 60, 120), 'knee': (0, 100, 200), 'ankle': (120, 60, 30), 'ground (bare sole)': (0, 0, 0)}
SHORT = {'crown': 'crown', 'eye line': 'eyes', 'chin': 'chin', 'shoulder': 'shoulder', 'nipples': 'nipple',
         'navel': 'navel', 'waistband CF (clothed)': 'wb CF', 'waistband side (clothed)': 'wb side',
         'waistband CB (clothed)': 'wb CB', 'crotch': 'crotch', 'gluteal fold': 'glut. fold', 'knee': 'knee',
         'ankle': 'ankle', 'ground (bare sole)': 'sole'}
CROPX = {'front': (330, 1270), 'back': (360, 1300), 'herleft': (420, 1360), 'herright': (304, 1244)}
TITLE = {'front': 'FRONT v14 (1696x2528)', 'back': 'BACK v14', 'herleft': 'HERLEFT v14', 'herright': 'HERRIGHT v14'}
try:
    FNT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    FNTB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    FNTS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
except OSError:
    FNT = FNTB = FNTS = ImageFont.load_default()


def sheet(kind):
    top, base = 150, 2560          # common sole line at sheet y = base
    labw = 330
    pw = [CROPX[v][1] - CROPX[v][0] for v in VIEWS]
    W, H = labw + sum(pw) + labw, base + 200
    sh = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sh, 'RGBA')
    x = labw
    px = {}
    for v, w in zip(VIEWS, pw):
        im = Image.open(f'{B}{v}/{kind}_v14clean.png').convert('RGB')
        x0, x1 = CROPX[v]
        dy = base - S[v]
        sh.paste(im.crop((x0, 0, x1, im.height)), (x, dy))
        px[v] = (x, x + w)
        d.rectangle([x, 0, x + w, top - 10], fill=(255, 255, 255))
        d.text((x + 20, 20), TITLE[v], fill=(0, 0, 0), font=FNTB)
        d.text((x + 20, 62), f'sole y {S[v]} -> sheet {base};  HH {HH[v]}' + (' (assumed)' if v == 'back' else ''),
               fill=(60, 60, 60), font=FNT)
        x += w
    d.rectangle([0, base + 30, W, H], fill=(255, 255, 255))
    # spec reference lines across the whole sheet (dashed grey)
    for k, sy in SPEC.items():
        Y = base - (SPEC_SOLE - sy)
        for xx in range(labw, W - labw, 24):
            d.line([(xx, Y), (xx + 12, Y)], fill=(90, 90, 90, 200), width=2)
        d.text((W - labw + 8, Y - 11), f'spec {SHORT[k]} h{int(SPEC_SOLE - sy)}', fill=(70, 70, 70), font=FNTS)
    # per-view landmark lines
    placed = {v: [] for v in VIEWS}
    for name, dd in LM.items():
        c = COL[name]
        for v in VIEWS:
            y = dd[v][0]
            if y is None:
                continue
            h = S[v] - y
            Y = base - h
            a, b = px[v]
            d.line([(a, Y), (b, Y)], fill=c + (230,), width=3)
            # label, nudged to avoid overlap
            ly = Y - 24
            while any(abs(ly - p) < 22 for p in placed[v]):
                ly -= 22
            placed[v].append(ly)
            d.rectangle([a + 4, ly, a + 220, ly + 21], fill=(255, 255, 255, 200))
            d.text((a + 8, ly), f'{SHORT[name]} h{h:.0f} ({h / HH[v]:.2f}HH)', fill=c, font=FNTS)
    # left legend: profile-to-front / back offsets
    d.text((10, 20), 'G1 v14 landmarks', fill=(0, 0, 0), font=FNTB)
    d.text((10, 62), f'{kind}; common sole line', fill=(0, 0, 0), font=FNT)
    d.text((10, 92), 'h = px above bare sole', fill=(0, 0, 0), font=FNT)
    yy = 200
    d.text((10, yy), 'front - profile (h):', fill=(0, 0, 0), font=FNT)
    yy += 30
    for name in LM:
        f, p = LM[name]['front'][0], LM[name]['herleft'][0]
        if f is None or p is None or name.startswith('ground'):
            continue
        dlt = (S['front'] - f) - (S['herleft'] - p)
        d.text((10, yy), f'{SHORT[name]:>10}: {dlt:+.0f}', fill=COL[name], font=FNT)
        yy += 28
    yy += 20
    d.text((10, yy), 'back - profile (h):', fill=(0, 0, 0), font=FNT)
    yy += 30
    for name in LM:
        f, p = LM[name]['back'][0], LM[name]['herleft'][0]
        if f is None or p is None or name.startswith('ground'):
            continue
        dlt = (S['back'] - f) - (S['herleft'] - p)
        d.text((10, yy), f'{SHORT[name]:>10}: {dlt:+.0f}', fill=COL[name], font=FNT)
        yy += 28
    yy += 20
    d.text((10, yy), 'front - back (h):', fill=(0, 0, 0), font=FNT)
    yy += 30
    for name in LM:
        f, p = LM[name]['front'][0], LM[name]['back'][0]
        if f is None or p is None or name.startswith('ground'):
            continue
        dlt = (S['front'] - f) - (S['back'] - p)
        d.text((10, yy), f'{SHORT[name]:>10}: {dlt:+.0f}', fill=COL[name], font=FNT)
        yy += 28
    d.text((10, base + 60), 'Dashed grey = spec canvas (taylor_spec.md §1, sole 2382, HH 320), drawn on the common sole line. '
           'Back HH assumed (chin hidden). Waistband lines are measured on the clothed images.', fill=(0, 0, 0), font=FNT)
    d.text((10, base + 95), 'Knee: front = patella centre (her right knee); back = crease apex - 10 (patella not drawn); '
           'profile = centre of the patella bulge on the front contour. Band-aids ignored.', fill=(0, 0, 0), font=FNT)
    sh.save(OUT + f'sheet_{kind}_aligned.png')
    sh.resize((W // 2, H // 2), Image.LANCZOS).save(OUT + f'sheet_{kind}_aligned_half.png')


sheet('bare')
sheet('clothed')
print(json.dumps({'sole': S, 'crown': C, 'irises': IR, 'navel_front': (NF, NFc), 'navel_profile': NP, 'fold_back': FB,
                  'patella_profile': (PP, PPmax), 'HH': HH}, default=float, indent=0))
