"""Touch regions for HIS body (same schema and check order as the old rig.json "regions"; body.js regionAt()).

python3 body_regions.py <body.png> <outdir>

Writes <outdir>/regions.json and <outdir>/review/regions_overlay.png (boxes, arm capsules, navel circle on a 0.4x
body) and <outdir>/review/regions_hitmap.png (every pixel coloured by the region regionAt() would return, same
check order, so overlaps resolve exactly as on the phone).

All numbers are body.png pixels (1664 x 2496), measured on the figure/skin masks (see NOTES.md):
  navel   skull barbell silver bbox x 805-871, y 966-1001 -> navel centre (838, 985)
  arms    figure rows split from the torso below y 800; centrelines: his right (image-left) 615 @ y800, 555 @ y900,
          488 @ y1000, wrist 442 @ y1062 (glove cuff starts y 1075); his left 1060 @ 800, 1117 @ 900, 1182 @ 1000,
          wrist 1233 @ 1062. Shoulder joints at the cap centres (660, 625) / (1025, 625). Upper arm about 99 px wide.
  hands   figure below the wrists: his right x 222-479, y to 1290; his left x 1195-1452, y to 1288
  legs    figure below the crotch (y 1300): x 473-1187, soles at y 2452
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + '/review', exist_ok=True)
REG = {
    "_note": ("Touch regions in body.png pixels (1664x2496, his front, display version with the fly closed), checked in this order: "
              "navel, stomach, face, chest, arm, hair, hairSides, hips, leg. Boxes are [x0, y0, x1, y1]. arm.lines "
              "are polylines (shoulder, elbow, wrist) with radius arm.r; arm.hands are boxes. His right = image-left."),
    "navel": {"x": 838, "y": 985, "r": 55},
    "stomach": [692, 848, 998, 1030],
    "face": [700, 315, 1010, 506],
    "chest": [672, 506, 1016, 860],
    "arm": {"r": 55,
            "lines": [[[660, 625], [555, 900], [442, 1062]], [[1025, 625], [1117, 900], [1233, 1062]]],
            "hands": [[222, 1068, 482, 1292], [1190, 1068, 1452, 1292]]},
    "hair": [588, 60, 1072, 330],
    "hairSides": [[588, 330, 700, 530], [1010, 330, 1072, 530]],
    "hips": [578, 1010, 1090, 1300],
    "leg": [470, 1290, 1192, 2455],
}
json.dump(REG, open(f'{OUT}/regions.json', 'w'), indent=1)

# ---- python mirror of body.js regionAt() ----
def in_box(b, x, y):
    return (x >= b[0]) & (x <= b[2]) & (y >= b[1]) & (y <= b[3])


def near_line(pts, r, x, y):
    hit = np.zeros(np.broadcast(x, y).shape, bool)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy or 1
        k = np.clip(((x - ax) * dx + (y - ay) * dy) / L, 0, 1)
        hit |= np.hypot(x - ax - k * dx, y - ay - k * dy) <= r
    return hit


ORDER = ['navel', 'stomach', 'face', 'chest', 'arm', 'hair', 'hips', 'leg']
COL = {'navel': (255, 255, 0), 'stomach': (255, 140, 0), 'face': (255, 60, 160), 'chest': (60, 120, 255),
       'arm': (0, 220, 120), 'hair': (180, 80, 255), 'hips': (0, 220, 255), 'leg': (230, 40, 40)}


def region_at(R, x, y):
    out = np.full(np.broadcast(x, y).shape, -1, int)
    free = lambda: out < 0
    n = R['navel']
    tests = [
        np.hypot(x - n['x'], y - n['y']) <= n['r'],
        in_box(R['stomach'], x, y),
        in_box(R['face'], x, y),
        in_box(R['chest'], x, y),
        np.any([near_line(l, R['arm']['r'], x, y) for l in R['arm']['lines']], 0) |
        np.any([in_box(b, x, y) for b in R['arm']['hands']], 0),
        in_box(R['hair'], x, y) | np.any([in_box(b, x, y) for b in R['hairSides']], 0),
        in_box(R['hips'], x, y),
        in_box(R['leg'], x, y),
    ]
    for i, t in enumerate(tests):
        out[free() & t] = i
    return out


S = 0.4
body = Image.open(SRC).convert('RGB')
W, H = body.size
small = body.resize((round(W * S), round(H * S)), Image.LANCZOS)
sw, sh = small.size
# hit map
yy, xx = np.mgrid[0:sh, 0:sw]
X, Y = (xx + 0.5) / S, (yy + 0.5) / S
lab = region_at(REG, X, Y)
a = np.asarray(small).astype(np.float32)
for i, k in enumerate(ORDER):
    m = lab == i
    a[m] = a[m] * 0.5 + np.float32(COL[k]) * 0.5
hm = Image.fromarray(a.astype(np.uint8))
d = ImageDraw.Draw(hm)
for i, k in enumerate(ORDER):
    d.rectangle((6, 6 + 16 * i, 18, 18 + 16 * i), fill=COL[k]); d.text((24, 6 + 16 * i), k, fill=(0, 0, 0))
hm.save(f'{OUT}/review/regions_hitmap.png')
# outline overlay
ov = small.copy()
d = ImageDraw.Draw(ov)
sc = lambda b: [v * S for v in b]
def box(b, k, w=2):
    d.rectangle(sc(b), outline=COL[k], width=w); d.text((b[0] * S + 3, b[1] * S + 2), k, fill=COL[k])
for k in ('stomach', 'face', 'chest', 'hair', 'hips', 'leg'):
    box(REG[k], k)
for b in REG['hairSides']:
    box(b, 'hair')
for b in REG['arm']['hands']:
    box(b, 'arm')
r = REG['arm']['r'] * S
for l in REG['arm']['lines']:
    p = [(x * S, y * S) for x, y in l]
    d.line(p, fill=COL['arm'], width=2)
    for (ax, ay), (bx, by) in zip(p[:-1], p[1:]):
        v = np.float32([bx - ax, by - ay]); v /= np.linalg.norm(v); nrm = np.float32([-v[1], v[0]]) * r
        d.line([(ax + nrm[0], ay + nrm[1]), (bx + nrm[0], by + nrm[1])], fill=COL['arm'], width=1)
        d.line([(ax - nrm[0], ay - nrm[1]), (bx - nrm[0], by - nrm[1])], fill=COL['arm'], width=1)
    for x, y in p:
        d.ellipse((x - r, y - r, x + r, y + r), outline=COL['arm'], width=1)
n = REG['navel']
d.ellipse(((n['x'] - n['r']) * S, (n['y'] - n['r']) * S, (n['x'] + n['r']) * S, (n['y'] + n['r']) * S),
          outline=COL['navel'], width=2)
d.text(((n['x'] + n['r']) * S + 2, n['y'] * S - 6), 'navel', fill=COL['navel'])
ov.save(f'{OUT}/review/regions_overlay.png')
print('ok', sw, sh)
