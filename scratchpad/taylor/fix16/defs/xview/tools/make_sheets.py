"""Final sheets for the fix16/defs cross-view step.
Writes into fix16/defs/sheets/:
  turnaround_bare_v16defs.png, turnaround_clothed_v16defs.png  (4 composites, crown-aligned, same scale, height 1200)
  before_after_bare.png   (v14 | v16defs per view, torso and legs crops at 1x)
  detail_regions.png      (2x crops: back + buttocks, profile buttocks/fold, abdomen, front groin, knees)
  xview_landmarks.png     (crown-aligned bare composites with the measured landmarks and the G1 targets)
Reads only; every input is a v14 base or a delivered v16defs composite."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D = f'{T}/fix16/defs'
OUT = f'{D}/sheets'
BG = (202, 202, 202)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(sz, bold=False): return ImageFont.truetype(FONTB if bold else FONT, sz)

ORDER = ['front', 'herleft', 'herright', 'back']          # as the v12 turnaround
LABEL = {'front': 'Front', 'herleft': 'Her left side', 'herright': 'Her right side', 'back': 'Back'}
# G1 common frame (DECISIONS S): shift each view so its crown sits at y 89. Crowns measured: front 78, back 77, profiles 89.
SHIFT = {'front': 11, 'back': 12, 'herleft': 0, 'herright': 0}
OLD_NOTE = ('OLD PARTS (T1): the head/face, chest and body outline are still v14. The v16 face, chest and outline jobs '
            'are NOT merged. New here: only the definition layer (v16defs).')

def v14(v, k): return Image.open(f'{T}/fix14/{v}/{k}_v14.png').convert('RGB')
def v16(v, k): return Image.open(f'{D}/{v}/{k}_v16defs.png').convert('RGB')

def common_frame(im, v, H=2496):
    """translate by SHIFT[v] (crown -> 89) into a 2496-tall canvas of the view's own width"""
    c = Image.new('RGB', (im.width, H), im.getpixel((5, 5)))   # fill with the view's own background grey (no seam)
    c.paste(im, (0, SHIFT[v]))
    return c

def _wrap(text, f, width):
    d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    words, cur, out = text.split(), '', []
    for w in words:
        t = (cur + ' ' + w).strip()
        if cur and d0.textlength(t, font=f) > width: out.append(cur); cur = w
        else: cur = t
    out.append(cur); return out

def header(width, title, sub=None, note=OLD_NOTE, pad=18):
    f1, f2, f3 = font(40, True), font(24), font(27, True)
    parts = [(ln, f1, (20, 20, 20), 48) for ln in _wrap(title, f1, width - 2 * pad)]
    if sub: parts += [(ln, f2, (60, 60, 60), 32) for ln in _wrap(sub, f2, width - 2 * pad)]
    parts += [(ln, f3, (190, 0, 0), 36) for ln in _wrap(note, f3, width - 2 * pad)]
    h = pad + sum(p[3] for p in parts) + pad
    im = Image.new('RGB', (width, h), (245, 245, 245)); d = ImageDraw.Draw(im); y = pad
    for ln, f, col, lh in parts: d.text((pad, y), ln, font=f, fill=col); y += lh
    return im

def vstack(ims, bg=(255, 255, 255)):
    W = max(i.width for i in ims); H = sum(i.height for i in ims)
    out = Image.new('RGB', (W, H), bg); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height
    return out

# ---------------------------------------------------------------- turnarounds
def body_xrange(v, pad=50):
    xs = []
    for k in ['bare', 'clothed']:
        a = np.asarray(v16(v, k)).astype(int)
        m = np.abs(a - a[5, 5]).max(2) > 12
        cols = np.where(m.any(0))[0]; xs += [cols.min(), cols.max()]
    return max(0, min(xs) - pad), max(xs) + pad

def turnaround(kind):
    H = 1200; s = H / 2496; gut = 24
    tiles = []
    for v in ORDER:
        x0, x1 = body_xrange(v)
        im = common_frame(v16(v, kind), v).crop((x0, 0, x1, 2496))
        tiles.append(im.resize((round(im.width * s), H), Image.LANCZOS))
    W = sum(t.width for t in tiles) + gut * (len(tiles) + 1)
    lab_h = 50
    body = Image.new('RGB', (W, H + lab_h), BG); d = ImageDraw.Draw(body); x = gut
    for v, t in zip(ORDER, tiles):
        body.paste(t, (x, 0))
        tw = d.textlength(LABEL[v], font=font(26))
        d.text((x + (t.width - tw) / 2, H + 10), LABEL[v], font=font(26), fill=(30, 30, 30)); x += t.width + gut
    hdr = header(W, f'Taylor, definition lines v16defs ({kind})',
                 sub='v14 base + v16defs layer. Crown-aligned (G1 common frame: crown y 89), one scale for all views, height 1200.')
    out = vstack([hdr, body]); p = f'{OUT}/turnaround_{kind}_v16defs.png'; out.save(p, optimize=True); print(p, out.size)

# ---------------------------------------------------------------- before / after
BA_X = {'front': (560, 1040), 'back': (600, 1060), 'herleft': (640, 1060), 'herright': (604, 1024)}
BA_TORSO = (430, 1320); BA_LEGS = (1300, 2340)
def before_after():
    gut, cap = 16, 34
    blocks = []
    for v in ORDER:
        x0, x1 = BA_X[v]
        cols = []
        for name, im in [('v14', v14(v, 'bare')), ('v16defs', v16(v, 'bare'))]:
            t = im.crop((x0, BA_TORSO[0], x1, BA_TORSO[1])); l = im.crop((x0, BA_LEGS[0], x1, BA_LEGS[1]))
            col = Image.new('RGB', (x1 - x0, cap + t.height + 8 + l.height), (255, 255, 255))
            d = ImageDraw.Draw(col); d.text((6, 4), f'{LABEL[v]}: {name}', font=font(22, True), fill=(20, 20, 20))
            col.paste(t, (0, cap)); col.paste(l, (0, cap + t.height + 8))
            d.text((6, cap + 4), f'torso y {BA_TORSO[0]}-{BA_TORSO[1]}', font=font(16), fill=(90, 90, 90))
            d.text((6, cap + t.height + 12), f'legs y {BA_LEGS[0]}-{BA_LEGS[1]}', font=font(16), fill=(90, 90, 90))
            cols.append(col)
        blk = Image.new('RGB', (sum(c.width for c in cols) + gut, cols[0].height), (255, 255, 255))
        blk.paste(cols[0], (0, 0)); blk.paste(cols[1], (cols[0].width + gut, 0)); blocks.append(blk)
    W = sum(b.width for b in blocks) + 40 * (len(blocks) - 1); H = max(b.height for b in blocks)
    body = Image.new('RGB', (W, H), (255, 255, 255)); x = 0
    for b in blocks:
        body.paste(b, (x, 0)); x += b.width
        if b is not blocks[-1]:
            ImageDraw.Draw(body).rectangle([x + 16, 0, x + 23, H], fill=(60, 60, 60)); x += 40
    hdr = header(W, 'Bare: v14 vs v16defs, torso and legs at 1x (native pixels, each view in its own v14 coordinates)')
    out = vstack([hdr, body]); p = f'{OUT}/before_after_bare.png'; out.save(p, optimize=True); print(p, out.size)

# ---------------------------------------------------------------- detail regions (2x)
TUFT_R2 = f'{D}/front/tuft_proposal/r2/bare_tuft_r2_composite.png'
def panel(im, box, scale, cap, sub=None):
    x0, y0, x1, y1 = box
    c = im.crop(box).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.LANCZOS)
    capH = 52   # same caption height for every panel so pairs line up
    p = Image.new('RGB', (c.width, c.height + capH), (255, 255, 255)); d = ImageDraw.Draw(p)
    d.text((4, 4), cap, font=font(20, True), fill=(20, 20, 20))
    if sub: d.text((4, 28), sub, font=font(16), fill=(90, 90, 90))
    p.paste(c, (0, capH)); return p

def row(title, panels, gut=14):
    W = sum(p.width for p in panels) + gut * (len(panels) - 1); Hh = max(p.height for p in panels)
    r = Image.new('RGB', (W, 44 + Hh + 18), (255, 255, 255)); d = ImageDraw.Draw(r)
    d.text((4, 6), title, font=font(28, True), fill=(0, 60, 140)); x = 0
    for p in panels: r.paste(p, (x, 44)); x += p.width + gut
    return r

def detail_regions():
    S = 2; rows = []
    bb = (650, 870, 1010, 1270)
    rows.append(row('Back: lower back and buttocks (bare), 2x',
                    [panel(v14('back', 'bare'), bb, S, 'back v14', f'x {bb[0]}-{bb[2]}, y {bb[1]}-{bb[3]}'),
                     panel(v16('back', 'bare'), bb, S, 'back v16defs')]))
    hl = (720, 990, 1020, 1320); hr = (1663 - 1020, 990, 1663 - 720, 1320)
    rows.append(row('Profiles: buttock form and gluteal fold (bare), 2x',
                    [panel(v14('herleft', 'bare'), hl, S, 'her left v14', f'x {hl[0]}-{hl[2]}, y {hl[1]}-{hl[3]}'),
                     panel(v16('herleft', 'bare'), hl, S, 'her left v16defs'),
                     panel(v14('herright', 'bare'), hr, S, 'her right v14', f'x {hr[0]}-{hr[2]}, y {hr[1]}-{hr[3]}'),
                     panel(v16('herright', 'bare'), hr, S, 'her right v16defs')]))
    ab = (620, 640, 980, 1000); cl = (660, 680, 800, 880); cr = (1663 - 800, 680, 1663 - 660, 880)
    rows.append(row('Abdomen: front ab line, ribs, hip V; profile costal margin (bare), 2x',
                    [panel(v14('front', 'bare'), ab, S, 'front v14', f'x {ab[0]}-{ab[2]}, y {ab[1]}-{ab[3]}'),
                     panel(v16('front', 'bare'), ab, S, 'front v16defs'),
                     panel(v14('herleft', 'bare'), cl, S, 'her left v14'), panel(v16('herleft', 'bare'), cl, S, 'her left v16'),
                     panel(v14('herright', 'bare'), cr, S, 'her right v14'), panel(v16('herright', 'bare'), cr, S, 'her right v16')]))
    g = (720, 1060, 880, 1200); tl = (640, 1010, 720, 1150); tr = (1663 - 720, 1010, 1663 - 640, 1150)
    rows.append(row('Front groin: vulva cleft and tuft (bare), 2x; profile tuft wisps (bare), 2x',
                    [panel(v14('front', 'bare'), g, S, 'front v14', f'x {g[0]}-{g[2]}, y {g[1]}-{g[3]}'),
                     panel(v16('front', 'bare'), g, S, 'front v16defs (delivered)'),
                     panel(Image.open(TUFT_R2).convert('RGB'), g, S, 'r2 tuft proposal', 'NOT merged (lead decision)'),
                     panel(v14('herleft', 'bare'), tl, S, 'her left v14'), panel(v16('herleft', 'bare'), tl, S, 'her left v16'),
                     panel(v14('herright', 'bare'), tr, S, 'her right v14'), panel(v16('herright', 'bare'), tr, S, 'her right v16')]))
    kf = (600, 1570, 1000, 1770)
    rows.append(row('Knees: front (bare), 2x',
                    [panel(v14('front', 'bare'), kf, S, 'front v14', f'x {kf[0]}-{kf[2]}, y {kf[1]}-{kf[3]}'),
                     panel(v16('front', 'bare'), kf, S, 'front v16defs')]))
    kb = (620, 1620, 1030, 1750)
    rows.append(row('Knees: back (bare), 2x  (v14 knee lines kept; the defs layer adds nothing here)',
                    [panel(v14('back', 'bare'), kb, S, 'back v14', f'x {kb[0]}-{kb[2]}, y {kb[1]}-{kb[3]}'),
                     panel(v16('back', 'bare'), kb, S, 'back v16defs')]))
    kl = (760, 1560, 960, 1770); kr = (1663 - 960, 1560, 1663 - 760, 1770)
    rows.append(row('Knees: profiles (bare), 2x',
                    [panel(v14('herleft', 'bare'), kl, S, 'her left v14', f'x {kl[0]}-{kl[2]}, y {kl[1]}-{kl[3]}'),
                     panel(v16('herleft', 'bare'), kl, S, 'her left v16defs'),
                     panel(v14('herright', 'bare'), kr, S, 'her right v14', f'x {kr[0]}-{kr[2]}, y {kr[1]}-{kr[3]}'),
                     panel(v16('herright', 'bare'), kr, S, 'her right v16defs')]))
    body = vstack(rows)
    hdr = header(body.width, 'Detail regions, v14 vs v16defs at 2x (Lanczos), bare',
                 sub='Coordinates are each view\'s own v14 pixels. Profiles: her-right crops are the mirror box (x -> 1663 - x) of her-left.')
    out = vstack([hdr, body]); p = f'{OUT}/detail_regions.png'; out.save(p, optimize=True); print(p, out.size)

# ---------------------------------------------------------------- landmark sheet
def landmarks_sheet(lm):
    s = 0.5; H = round(2496 * s); gut = 20; left = 190
    tiles = []
    for v in ORDER:
        x0, x1 = body_xrange(v, pad=30)
        im = common_frame(v16(v, 'bare'), v).crop((x0, 0, x1, 2496))
        tiles.append((v, im.resize((round(im.width * s), H), Image.LANCZOS)))
    W = left + sum(t.width for _, t in tiles) + gut * (len(tiles) + 1)
    body = Image.new('RGB', (W, H + 50), BG); d = ImageDraw.Draw(body)
    colors = {'knee': (0, 70, 220), 'gluteal_fold': (200, 0, 160), 'navel': (0, 150, 0), 'ribcage_top': (230, 120, 0),
              'ribcage_low': (230, 120, 0), 'ankle_bone': (0, 170, 190), 'crotch': (220, 0, 0)}
    x = left + gut
    for v, t in tiles:
        body.paste(t, (x, 0))
        for name, val in lm['common'][v].items():
            if val is None: continue
            yy = val * s
            d.line([(x + 4, yy), (x + t.width - 4, yy)], fill=colors[name], width=3)
            lx = x + 6 if name in ('ribcage_low', 'gluteal_fold') else x + t.width - 70
            d.text((lx, yy - 18), f'{val:g}', font=font(14, True), fill=colors[name])
        tw = d.textlength(LABEL[v], font=font(22)); d.text((x + (t.width - tw) / 2, H + 12), LABEL[v], font=font(22), fill=(30, 30, 30))
        x += t.width + gut
    # G1 targets (common y), dashed across the whole sheet, drawn over the tiles
    for name, ty in lm['g1_target_common'].items():
        if ty is None: continue
        yy = ty * s
        for xx in range(left, W, 16): d.line([(xx, yy), (xx + 7, yy)], fill=colors[name], width=1)
        d.text((4, yy - 9), f'{name} G1 {ty}', font=font(14, True), fill=colors[name])
    hdr = header(W, 'Cross-view landmarks (bare), crown-aligned G1 common frame (crown y 89), scale 0.5',
                 sub='Solid = measured on the v16defs composites (value = common-frame y). Dashed = G1 target (DECISIONS S). '
                     'Gaps on the fold, navel, crotch and back ankle are v14 geometry, moved by G1 in v15.')
    out = vstack([hdr, body]); p = f'{OUT}/xview_landmarks.png'; out.save(p, optimize=True); print(p, out.size)

if __name__ == '__main__':
    import sys
    lm = json.load(open(f'{D}/xview/landmarks.json'))
    turnaround('bare'); turnaround('clothed'); before_after(); detail_regions(); landmarks_sheet(lm)
