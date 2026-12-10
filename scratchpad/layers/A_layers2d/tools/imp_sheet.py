"""Contact sheet for the shirt impression study: impression/SHEET.jpg (+ zoom crops, placement diagram,
the same layer on the original-face front, and the one model-edit comparison). NOT CANON."""
import numpy as np, json, os
from PIL import Image, ImageDraw

A = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/A_layers2d'
O = A + '/impression'
S0 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_front.png'
LV = ['barely_there', 'subtle', 'visible_tight_top']
NIP = json.load(open(O + '/IMPRESSION.json'))['nipple_estimate']
src = Image.open(A + '/src/clothed_front_v2.png').convert('RGB')
ims = [src] + [Image.open(f'{O}/front_v2_impression_{k}_NOT_CANON.png').convert('RGB') for k in LV]
names = ['v2 front as is'] + [k.replace('_', ' ') for k in LV]

# --- the same relief + print-bend layers on the ORIGINAL-face front (rows 605+ are identical in both fronts)
old = np.asarray(Image.open(S0).convert('RGB')).astype(np.float64)
v2 = np.asarray(src).astype(np.float64)
same_rows = bool((old[606:] == v2[606:]).all())
outs_old = {}
for k in LV:
    pat = np.asarray(Image.open(f'{O}/printbend_{k}.png')).astype(np.float64)
    rel = np.asarray(Image.open(f'{O}/relief_{k}.png')).astype(np.float64)
    o = old.copy()
    for L in (pat, rel):
        a = L[..., 3:4] / 255.0
        o = o * (1 - a) + L[..., :3] * a
    o8 = np.round(o).clip(0, 255).astype(np.uint8)
    if k == 'subtle':
        Image.fromarray(o8).save(f'{O}/front_ORIGINALFACE_impression_subtle_NOT_CANON.png')
    outs_old[k] = o8
v2sub = np.asarray(ims[2])
identical_to_v2_layer_result_below_605 = bool((outs_old['subtle'][606:] == v2sub[606:]).all())

# --- zoom crops (full res 4x) for each point, saved individually too
zooms = {}
for side, (cx, cy) in NIP.items():
    b = (int(cx) - 30, int(cy) - 25, int(cx) + 30, int(cy) + 35)
    row = []
    for nm, im in zip(names, ims):
        row.append(im.crop(b).resize((240, 240), Image.LANCZOS))
    zooms[side] = row
    strip = Image.new('RGB', (4 * 244, 262), (255, 255, 255))
    d = ImageDraw.Draw(strip)
    for i, t in enumerate(row):
        strip.paste(t, (i * 244, 20)); d.text((i * 244 + 2, 4), names[i], fill=(0, 0, 0))
    strip.save(f'{O}/zoom4x_{side}.png')

# --- placement diagram
chest_box = (660, 620, 1030, 850)
dia = src.crop(chest_box).resize(((chest_box[2] - chest_box[0]) * 2, (chest_box[3] - chest_box[1]) * 2), Image.LANCZOS)
arr = np.asarray(dia).astype(np.float64)
arr = np.clip((arr - 8) * 2.6, 0, 255)          # lift the black so the chest form shows
dia = Image.fromarray(arr.astype(np.uint8))
d = ImageDraw.Draw(dia)
X = lambda x: (x - chest_box[0]) * 2
Y = lambda y: (y - chest_box[1]) * 2
d.line([(X(843), Y(625)), (X(843), Y(845))], fill=(0, 200, 255), width=1)                  # midline
d.line([(X(682), Y(744.5)), (X(1004), Y(744.5))], fill=(255, 200, 0), width=1)            # chest apex row (HIM_DETAILS 1.82 heads)
for (x0, x1) in ((690, 843), (843, 1000)):
    d.line([(X(x0), Y(808)), (X(x1), Y(808))], fill=(120, 255, 120), width=2)               # mound spans at the under-curve
for (hx, hy) in ((778.6, 740.3), (910.8, 728.6)):
    d.ellipse([X(hx) - 5, Y(hy) - 5, X(hx) + 5, Y(hy) + 5], outline=(255, 120, 0), width=2)  # sheen centroids
for side, (cx, cy) in NIP.items():
    d.ellipse([X(cx) - 7, Y(cy) - 7, X(cx) + 7, Y(cy) + 7], outline=(255, 0, 80), width=3)
    d.line([(X(cx - 8.5), Y(cy)), (X(cx + 8.5), Y(cy))], fill=(255, 0, 80), width=1)
d.rectangle([0, 0, dia.width, 34], fill=(0, 0, 0))
d.text((6, 4), 'blue: body midline x843   yellow: chest apex row y744.5 (HIM_DETAILS)   green: mound spans', fill=(255, 255, 255))
d.text((6, 18), 'orange: sheen centroids of each mound   magenta: chosen points (765,747) (921,747) + bar length', fill=(255, 255, 255))
dia.save(f'{O}/placement_diagram.png')

# --- relief-only views (contrast x4 on flat black)
rel_tiles = []
for k in LV:
    r = np.asarray(Image.open(f'{O}/relief_{k}.png')).astype(np.float64)
    t = []
    for side, (cx, cy) in NIP.items():
        c = r[int(cy) - 25:int(cy) + 35, int(cx) - 30:int(cx) + 30]
        base = np.full(c.shape[:2] + (3,), 28.0)
        a = c[..., 3:4] / 255.0
        o = np.clip(((base * (1 - a) + c[..., :3] * a) - 10) * 4, 0, 255).astype(np.uint8)
        t.append(Image.fromarray(o).resize((180, 180), Image.NEAREST))
    rel_tiles.append(t)

# --- model-edit comparison
vpath = A + '/venice/seedream_impression_1_1664.png'
have_v = os.path.exists(vpath)
if have_v:
    vim = Image.open(vpath).convert('RGB')

# --- assemble
Wd = 1800
sheet = Image.new('RGB', (Wd, 2330), (250, 250, 250))
d = ImageDraw.Draw(sheet)
d.text((14, 8), 'Shirt impression layer (decision AS) - NOT CANON prototype. Thin black jersey tee: soft nipple point + faint horizontal barbell ridge, fabric shading only, no metal. Print bends <= 1.3 px.', fill=(0, 0, 0))
y = 30
# row 1: full figures
for i, im in enumerate(ims):
    t = im.resize((300, 450), Image.LANCZOS)
    sheet.paste(t, (14 + i * 310, y + 16)); d.text((14 + i * 310, y), names[i] + ' (full, 0.18x)', fill=(0, 0, 0))
d.text((1260, y + 20), 'At full-figure scale the impression is\nbelow visibility on purpose: it is a\n15-20 px detail on a 2496 px tall image.\nSee the 1x and 4x rows.', fill=(0, 0, 0))
y += 480
# row 2: chest at 1x
cb = (700, 670, 1000, 830)
for i, im in enumerate(ims):
    sheet.paste(im.crop(cb), (14 + i * 310, y + 16)); d.text((14 + i * 310, y), names[i] + ' (chest 1:1)', fill=(0, 0, 0))
y += 190
# row 3: chest at 2x for the two stronger levels + source
for i, idx in enumerate([0, 2, 3]):
    c = ims[idx].crop((720, 705, 960, 795)).resize((480, 180), Image.LANCZOS)
    sheet.paste(c, (14 + i * 490, y + 16)); d.text((14 + i * 490, y), names[idx] + ' (2x)', fill=(0, 0, 0))
y += 210
# rows 4-5: 4x zooms
for side in ('hisright', 'hisleft'):
    for i, t in enumerate(zooms[side]):
        sheet.paste(t, (14 + i * 250, y + 16)); d.text((14 + i * 250, y), f'{names[i]} - his {side[3:]} (4x)', fill=(0, 0, 0))
    y += 262
# relief-only tiles next to the zooms
yy0 = y - 2 * 262
d.text((1030, yy0), 'relief layer alone, contrast x4 on flat black (his right | his left)', fill=(0, 0, 0))
for i, t in enumerate(rel_tiles):
    sheet.paste(t[0], (1030, yy0 + 16 + i * 170)) if False else None
for i, (k, t) in enumerate(zip(LV, rel_tiles)):
    sheet.paste(t[0].resize((150, 150)), (1030, yy0 + 18 + i * 168)); sheet.paste(t[1].resize((150, 150)), (1185, yy0 + 18 + i * 168))
    d.text((1340, yy0 + 80 + i * 168), k.replace('_', ' '), fill=(0, 0, 0))
# row 6: placement diagram + model comparison
sheet.paste(dia.resize((555, 345)), (14, y + 16)); d.text((14, y), 'where the points go (chest lifted x2.6 so the form shows)', fill=(0, 0, 0))
if have_v:
    vb = (690, 650, 1000, 830)
    sheet.paste(src.crop(vb), (590, y + 16)); d.text((590, y), 'v2 as is', fill=(0, 0, 0))
    sheet.paste(ims[2].crop(vb), (910, y + 16)); d.text((910, y), 'layer method: subtle', fill=(0, 0, 0))
    sheet.paste(vim.crop(vb), (1230, y + 16)); d.text((1230, y), 'one image-model edit (same ask, plain prompt)', fill=(0, 0, 0))
    dm = json.load(open(A + '/venice/drift_measure.json'))
    d.text((590, y + 205), f"Model edit: drew a silver bar with balls ON the shirt (his right, at the chest edge) and a dark disc (his left):\nmetal visible, wrong place, not a matching pair. It also redrew the whole image: face mean change {dm['face']['mean_abs']} levels,\n{dm['whole']['pct_gt8']}% of all pixels changed by >8 levels; the septum ring turned dark. Layer method: {dm['layer_method_subtle_whole']['changed_px']} px changed, all on the tee.", fill=(0, 0, 0))
y += 380
d.text((14, y), f'Same layers on the ORIGINAL-face front: rows below y605 identical in both fronts = {same_rows}; result identical to the v2 result below y605 = {identical_to_v2_layer_result_below_605}. File: impression/front_ORIGINALFACE_impression_subtle_NOT_CANON.png', fill=(0, 0, 0))
sheet = sheet.crop((0, 0, Wd, y + 30))
sheet.save(O + '/SHEET.jpg', quality=90)
print('same_rows', same_rows, 'identical', identical_to_v2_layer_result_below_605, sheet.size)
