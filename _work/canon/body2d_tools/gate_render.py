"""gate_render.py: for every removable item built in this job, the full figure with it off (the merged layer set from
under/final, the item's parts left out, its underlayer parts drawn), at 1/3 size, a dressed | off crop of its zone at
2x, and the seam numbers of its underlayer:
  colour_step: mean colour 1-3 px inside the underlayer's edge minus 1-3 px outside it (off picture), per channel
  edge_step: mean |luma step| across the underlayer's edge, and his own mean |luma step| between neighbours in the
             same band of the dressed picture (the same pixels, without the piece's own edges)
  gaps: pixels inside the item's footprint that show the flat background in the off picture with 6+ of their 8
        neighbours not background (a hole)
  outside_changed: pixels more than 3 px outside the item's footprint that differ by more than 1 level from dressed
usage: python3 gate_render.py --out ../under [--only nails/R nails/L]"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image
import ulib

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--only', nargs='*', help='item folders to render (default: all); the summary sheet is made only for all')
a = ap.parse_args()
U = a.out
F = os.path.join(U, 'final')
L = ulib.Layers()
mj = json.load(open(os.path.join(F, 'merge.json')))
merged = {}
for n in mj['changed']:
    if n == 'p_septum':
        pf = L.parts['p_septum']['face']
        spr = np.asarray(Image.open(os.path.join(F, 'layers', 'face', 'p_septum.png')).convert('RGBA'))
        ax, ay = pf['neutral_anchor']; px, py = pf['pivot']
        ox, oy = int(round(ax - px)), int(round(ay - py))
        full = np.zeros((L.H, L.W, 4), np.uint8); full[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
        merged[n] = full
    else:
        merged[n] = np.asarray(Image.open(os.path.join(F, 'layers', L.parts[n]['file'])).convert('RGBA'))
under = {n: np.asarray(Image.open(os.path.join(U, v['file'])).convert('RGBA')) for n, v in mj['under'].items()}
DRESSED_EXTRA = ['jeans_ankles_R', 'jeans_ankles_L']     # the jeans item draws them (under the boots)
ITEMS = [  # (folder, label, parts off, underlayer parts on, zone box)
    ('ears/p_helix_L', 'helix stud, his left ear', ['p_helix_L'], ['skin_ear_under_helix_L'], (975, 335, 1030, 395)),
    ('ears/p_midhoop_L', 'mid hoop, his left ear', ['p_midhoop_L'], ['skin_ear_under_midhoop_L'], (970, 360, 1030, 420)),
    ('ears/p_lobe_L', 'lobe hoop, his left ear', ['p_lobe_L'], ['skin_ear_under_lobe_L'], (935, 400, 995, 465)),
    ('ears/p_rim_R', 'rim hoop, his right ear', ['p_rim_R'], ['skin_ear_under_rim_R'], (660, 385, 720, 445)),
    ('ears/p_lobe_R', 'lobe hoop, his right ear', ['p_lobe_R'], ['skin_ear_under_lobe_R'], (700, 420, 770, 480)),
    ('face/p_septum', 'septum ring', ['p_septum'], [], (800, 405, 880, 465)),
    ('face/p_brow', 'brow barbell', ['p_brow'], [], (895, 290, 950, 350)),
    ('face/p_vamp_R', 'vampire bite, his right', ['p_vamp_R'], [], (800, 450, 850, 495)),
    ('face/p_vamp_L', 'vampire bite, his left', ['p_vamp_L'], [], (835, 445, 885, 495)),
    ('navel', 'skull navel barbell', ['p_navel_skull'], ['skin_navel_under'], (785, 940, 895, 1025)),
    ('nails/R', 'black polish, his right hand', ['nails_R'], ['skin_tips_R'], (210, 1130, 345, 1300)),
    ('nails/L', 'black polish, his left hand', ['nails_L'], ['skin_tips_L'], (1328, 1130, 1462, 1300)),
    ('neck_under', 'choker', ['choker'], ['skin_neck_under'], (770, 470, 925, 570)),
    ('hands_R', 'fingerless glove, his right hand', ['gloves_R'], ['skin_hands_under_R'], (250, 1050, 460, 1300)),
    ('hands_L', 'fingerless glove, his left hand', ['gloves_L'], ['skin_hands_under_L'], (1210, 1050, 1420, 1300)),
    ('feet_R/boot_off', 'combat boot, his right (sock on)', ['boots_R'], ['socks_R'], (440, 1950, 730, 2496)),
    ('feet_R/sock_off', 'black sock, his right (boot off too)', ['boots_R'], ['skin_feet_R'], (440, 1950, 730, 2496)),
    ('feet_L/boot_off', 'combat boot, his left (sock on)', ['boots_L'], ['socks_L'], (935, 1950, 1220, 2496)),
    ('feet_L/sock_off', 'black sock, his left (boot off too)', ['boots_L'], ['skin_feet_L'], (935, 1950, 1220, 2496)),
]


if a.only:
    ITEMS = [t for t in ITEMS if t[0] in a.only]


def compose(off_parts, on_parts, box=None):
    names = [n for n in L.built() if n not in merged and n not in off_parts]
    extra = {n: (L.z(n), v) for n, v in merged.items() if n not in off_parts}
    for n in DRESSED_EXTRA + on_parts:
        extra[n] = (L.z(n), under[n])
    return ulib.composite(L, names, extra=extra, box=box)


dressed, _ = compose([], [])
bg = np.round(L.bg)
sheet_tiles = []
summary = {}
for folder, label, off, on, box in ITEMS:
    od = os.path.join(U, folder); os.makedirs(od, exist_ok=True)
    offp, _ = compose(off, on)
    third = cv2.resize(np.clip(offp, 0, 255).astype(np.uint8), (L.W // 3, L.H // 3), interpolation=cv2.INTER_AREA)
    Image.fromarray(third).save(os.path.join(od, 'full_off_third.png'))
    sheet_tiles.append((label, third))
    x0, y0, x1, y1 = box
    dz, oz = dressed[y0:y1, x0:x1], offp[y0:y1, x0:x1]
    ulib.up(np.concatenate([dz, np.full((y1 - y0, 2, 3), 40.0), oz], 1), 2).save(os.path.join(od, 'zone_2x.png'))
    # footprint of the item, edge of its underlayer
    foot = np.zeros((L.H, L.W), bool)
    for n in off:
        foot |= (merged[n] if n in merged else L.rgba(n))[..., 3] > 0
    k3 = np.ones((3, 3), np.uint8)
    near3 = cv2.dilate(foot.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    d = np.abs(offp - dressed).max(2)
    m = dict(outside_changed=int(((d > 1) & ~near3).sum()))
    isbg = (np.abs(np.round(offp) - bg).max(2) <= 3)
    nbg = cv2.filter2D((~isbg).astype(np.float32), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - (~isbg)
    m['gaps'] = int((foot & isbg & (nbg >= 6)).sum())
    if on:
        ua = np.zeros((L.H, L.W), bool)
        for n in on:
            ua |= under[n][..., 3] > 127
        ua &= cv2.dilate(foot.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        lum = offp.mean(2); dl = dressed.mean(2)
        inn = ua & ~(cv2.erode(ua.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
        out_ = ~ua & (cv2.dilate(ua.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~isbg
        inn &= ~isbg
        if inn.any() and out_.any():
            m['colour_step'] = [round(float(v), 2) for v in offp[inn].mean(0) - offp[out_].mean(0)]
        e_in = ua & ~(cv2.erode(ua.astype(np.uint8), k3) > 0)
        steps, own = [], []
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            sh = np.roll(np.roll(ua, -dy, 0), -dx, 1)
            sl = np.roll(np.roll(lum, -dy, 0), -dx, 1)
            sb = np.roll(np.roll(isbg, -dy, 0), -dx, 1)
            sdl = np.roll(np.roll(dl, -dy, 0), -dx, 1)
            e = e_in & ~sh & ~isbg & ~sb
            steps.append(np.abs(lum - sl)[e])
            band = (cv2.dilate(ua.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~near3 & ~isbg & ~sb
            own.append(np.abs(dl - sdl)[band])
        st_ = np.concatenate(steps); ow = np.concatenate(own)
        m['edge_step'] = dict(mean=round(float(st_.mean()), 2) if len(st_) else None, px=int(len(st_)),
                              his_mean=round(float(ow.mean()), 2) if len(ow) else None)
    json.dump(m, open(os.path.join(od, 'seam.json'), 'w'), indent=1)
    summary[folder] = m
if a.only:
    old = json.load(open(os.path.join(U, 'final', 'seams.json')))
    old.update(summary)
    json.dump(old, open(os.path.join(U, 'final', 'seams.json'), 'w'), indent=1)
    print(json.dumps(summary, indent=0))
    raise SystemExit(0)
# one sheet of every item-off figure
cols = 6
w_, h_ = sheet_tiles[0][1].shape[1], sheet_tiles[0][1].shape[0]
sc = 0.5
tw, th = int(w_ * sc), int(h_ * sc)
rows = (len(sheet_tiles) + cols - 1) // cols
from PIL import ImageDraw
sh = Image.new('RGB', (cols * (tw + 6), rows * (th + 18)), (40, 40, 40))
dd = ImageDraw.Draw(sh)
for i, (lab, im) in enumerate(sheet_tiles):
    r, c = divmod(i, cols)
    sh.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), (c * (tw + 6), r * (th + 18) + 16))
    dd.text((c * (tw + 6) + 2, r * (th + 18) + 2), lab[:38], fill=(255, 255, 255))
sh.save(os.path.join(U, 'final', 'all_items_off_sixth.png'))
Image.fromarray(cv2.resize(np.clip(dressed, 0, 255).astype(np.uint8), (L.W // 3, L.H // 3), interpolation=cv2.INTER_AREA)).save(os.path.join(U, 'final', 'dressed_third.png'))
json.dump(summary, open(os.path.join(U, 'final', 'seams.json'), 'w'), indent=1)
print(json.dumps(summary, indent=0))
