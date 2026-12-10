#!/usr/bin/env python3
"""O1 owner drafts: flat, true-scale line art of the rose, heart and tally on a plain skin swatch, plus the tongue
barbell and the two nipple barbells as jewellery only. Every panel carries a centimetre bar at its own scale.
Output: canon/owner/O1_drafts.png (and a smaller preview)."""
import sys, os, json, numpy as np, cv2
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import Image, ImageDraw, ImageFont
import a2_tattoos as A2

ANCH = json.load(open(os.path.join(FOUND, 'anchors_v2.json')))
BODY = ANCH['scale']['body_px_per_mm']       # 1.448 px per mm at 1x on the body
FACE = ANCH['scale']['face_px_per_mm']       # 1.6 px per mm at 1x on the face
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
PAGE = (236, 236, 234)
INKTXT = (40, 40, 44)


def f(sz, bold=False): return ImageFont.truetype(FONTB if bold else FONT, sz)


def skin_colour():
    F = load_rgb(FINAL).astype(np.float32)
    patch = F[1112:1128, 990:1060].reshape(-1, 3)        # lit lower belly, right of the navel ring
    return tuple(int(v) for v in np.median(patch, 0))


def tattoo_on_swatch(layers, scale, skin, pad_mm=8):
    rgba, (x0, y0) = A2.render_layers(layers, scale=scale, pad=pad_mm * BODY)
    h, w = rgba.shape[:2]
    base = np.zeros((h, w, 3), np.float32) + np.asarray(skin, np.float32)
    out = A2.stamp(base, rgba, (0, 0), skin_ref=skin)
    return np.clip(out, 0, 255).astype(np.uint8)


def cm_bar(draw, x, y, px_per_cm, n_cm, label_font):
    for i in range(n_cm):
        col = INKTXT if i % 2 == 0 else (255, 255, 255)
        draw.rectangle([x + i * px_per_cm, y, x + (i + 1) * px_per_cm, y + 8], fill=col, outline=INKTXT)
    draw.text((x, y + 12), f'{n_cm} cm', font=label_font, fill=INKTXT)


def silver_ball(canvas, cx, cy, r, ss=4):
    """A polished silver ball: cool grey body, soft dark rim, one bright highlight up-left (matches the navel ball)."""
    h, w = canvas.shape[:2]
    R = int(np.ceil(r + 2))
    x0, y0 = int(cx - R), int(cy - R)
    yy = np.mgrid[0:(2 * R) * ss, 0:(2 * R) * ss][0].astype(np.float32) / ss + y0
    xx = np.mgrid[0:(2 * R) * ss, 0:(2 * R) * ss][1].astype(np.float32) / ss + x0
    d = np.hypot(xx - cx, yy - cy) / r
    inside = (d <= 1).astype(np.float32)
    hl = np.exp(-((xx - (cx - 0.35 * r)) ** 2 + (yy - (cy - 0.38 * r)) ** 2) / (2 * (0.16 * r) ** 2))
    body = 0.78 - 0.30 * d ** 2 + 0.10 * (yy - cy) / r          # lighter on top, bounce light low
    val = np.clip(body + 0.55 * hl, 0, 1.05)
    rgb = np.stack([val * 205 + 12, val * 208 + 12, val * 214 + 14], -1)
    rim = np.clip((d - 0.86) / 0.14, 0, 1)[..., None]
    rgb = rgb * (1 - 0.55 * rim) + np.array([70, 72, 78]) * 0.55 * rim
    a = cv2.resize(inside, (2 * R, 2 * R), interpolation=cv2.INTER_AREA)
    c = cv2.resize(rgb * inside[..., None], (2 * R, 2 * R), interpolation=cv2.INTER_AREA) / np.maximum(a[..., None], 1e-4)
    ys0, xs0 = max(y0, 0), max(x0, 0); ys1, xs1 = min(y0 + 2 * R, h), min(x0 + 2 * R, w)
    sub = canvas[ys0:ys1, xs0:xs1].astype(np.float32)
    aa = a[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0, None]; cc = c[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    canvas[ys0:ys1, xs0:xs1] = np.clip(sub * (1 - aa) + cc * aa, 0, 255).astype(np.uint8)


def silver_bar(canvas, p0, p1, wd, ss=4, dashed=False):
    h, w = canvas.shape[:2]
    m = np.zeros((h * ss, w * ss), np.uint8)
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    if dashed:
        n = 7
        for i in range(n):
            if i % 2: continue
            a = p0 + (p1 - p0) * i / n; b = p0 + (p1 - p0) * (i + 1) / n
            cv2.line(m, tuple((a * ss).astype(int)), tuple((b * ss).astype(int)), 255, max(1, int(wd * ss)), cv2.LINE_AA)
    else:
        cv2.line(m, tuple((p0 * ss).astype(int)), tuple((p1 * ss).astype(int)), 255, max(1, int(wd * ss)), cv2.LINE_AA)
    a = cv2.resize(m.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)[..., None]
    # a lit top edge on a horizontal bar, a lit left edge on a vertical one
    col = np.array([182, 186, 194], np.float32)
    canvas[:] = np.clip(canvas * (1 - a) + col * a * (0.75 if dashed else 1.0) + canvas * a * (0.25 if dashed else 0), 0, 255).astype(np.uint8)


def jewellery_panel(kind, scale_px_mm, enlarge, size):
    """kind 'tongue' (vertical bar, two balls: side view + top view) or 'nipple' (horizontal bar, two balls)."""
    W_, H_ = size
    cv = np.zeros((H_, W_, 3), np.uint8) + np.array([228, 226, 224], np.uint8)
    k = scale_px_mm * enlarge
    if kind == 'tongue':
        bar_d, bar_len, ball_d = 1.6, 16.0, 6.0
        cx = W_ * 0.30; cy = H_ * 0.50
        top = cy - bar_len / 2 * k; bot = cy + bar_len / 2 * k
        silver_bar(cv, (cx, top), (cx, bot), bar_d * k)
        silver_ball(cv, cx, top, ball_d / 2 * k); silver_ball(cv, cx, bot, ball_d / 2 * k)
        silver_ball(cv, W_ * 0.74, cy, ball_d / 2 * k)          # top view: only the top ball shows
    else:
        bar_d, bar_len, ball_d = 1.6, 14.0, 4.5
        cy = H_ * 0.48
        for j, cx in enumerate((W_ * 0.27, W_ * 0.73)):
            l = cx - bar_len / 2 * k; r = cx + bar_len / 2 * k
            silver_bar(cv, (l + ball_d / 2 * k, cy), (r - ball_d / 2 * k, cy), bar_d * k, dashed=True)
            silver_ball(cv, l, cy, ball_d / 2 * k); silver_ball(cv, r, cy, ball_d / 2 * k)
    return cv


def dashed_outline(img, mask, col=(40, 90, 230), dash=6, th=2):
    """Blue dashes around a bool mask (marks the part I completed)."""
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        c = c[:, 0, :]
        for i in range(0, len(c), 2 * dash):
            seg = c[i:i + dash]
            if len(seg) > 1:
                cv2.polylines(img, [seg.reshape(-1, 1, 2)], False, col, th, cv2.LINE_AA)


def swoosh_panels(F, fr, side, zoom):
    """Three views of one hip at `zoom`: as drawn in his picture; and completions A and B on bare skin, with the art's own
    pixels kept above the belt line and the completed part outlined in blue dashes."""
    tj = json.load(open(os.path.join(FOUND, 'tattoos', 'tattoos.json')))
    # bare skin under the belt: the art's own skin shading continued downward (A2.hip_bare_skin, shared with A2's seam
    # tone check since fix round 2)
    crop, base0, to_skin, sk, (X0, Y0, X1, Y1) = A2.hip_bare_skin(fr, side)
    out = [crop]
    for o in 'AB':
        base = base0.copy()
        rgba, (ox, oy), _ = A2.swoosh_completion(tj['swoosh_fits'][o], side, fr)     # exactly what would be stamped
        full = np.zeros((H, W, 4), np.float32)
        full[int(oy):int(oy) + rgba.shape[0], int(ox):int(ox) + rgba.shape[1]] = rgba
        part = full[Y0:Y1, X0:X1].copy()
        st = A2.stamp(base, part, (0, 0), skin_ref=tuple(sk))
        big = cv2.resize(np.clip(st, 0, 255).astype(np.uint8), None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
        m = cv2.resize((part[..., 3] > 0.15).astype(np.uint8), None, fx=zoom, fy=zoom, interpolation=cv2.INTER_NEAREST) > 0
        dashed_outline(big, m)
        out.append(big)
    out[0] = cv2.resize(out[0], None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
    return out, (X0, Y0, X1, Y1)


def main():
    skin = skin_colour()
    rose = A2.rose_layers(); heart = A2.heart_layers(); tally, _ = A2.tally_layers(n_marker=4)
    PW, PH = 2400, 3120
    page = Image.new('RGB', (PW, PH), PAGE)
    dr = ImageDraw.Draw(page)
    dr.text((40, 26), 'Taylor: tattoo and jewellery drafts for your OK (flat, not on the body yet)', font=f(40, True), fill=INKTXT)
    dr.text((40, 80), 'Each tattoo is shown twice on a plain patch of his skin colour: actual size as it sits on his body in the '
                      'front view, and enlarged so you can read the lines.', font=f(24), fill=INKTXT)
    dr.text((40, 112), 'The bars under each panel are centimetres at that panel\'s size. Tell me what to change: shape, size, '
                       'line weight, placement words.', font=f(24), fill=INKTXT)

    def panel(img_small, img_big, x, y, title, lines, big_scale, small_scale, cm_small=2, cm_big=None):
        dr.text((x, y), title, font=f(30, True), fill=INKTXT)
        for i, t in enumerate(lines):
            dr.text((x, y + 40 + i * 28), t, font=f(22), fill=INKTXT)
        ty = y + 50 + 28 * len(lines)
        page.paste(Image.fromarray(img_small), (x, ty))
        dr.text((x, ty + img_small.shape[0] + 44), 'actual size', font=f(18), fill=INKTXT)
        cm_bar(dr, x, ty + img_small.shape[0] + 6, small_scale * 10, cm_small, f(16))
        bx = x + img_small.shape[1] + 40
        page.paste(Image.fromarray(img_big), (bx, ty))
        cm_bar(dr, bx, ty + img_big.shape[0] + 6, big_scale * 10, cm_big or cm_small, f(16))
        dr.text((bx + (cm_big or cm_small) * big_scale * 10 + 16, ty + img_big.shape[0] + 4), 'enlarged', font=f(18), fill=INKTXT)
        return ty + max(img_small.shape[0], img_big.shape[0]) + 60

    # rose (1x and 2.6x)
    r1 = tattoo_on_swatch(rose, 1.0, skin); r3 = tattoo_on_swatch(rose, 2.6, skin)
    sz = A2.render_layers(rose, 1.0, pad=0)[0].shape
    panel(r1, r3, 40, 170, 'Rose with a leafy vine (his left pec, vine up to the shoulder)',
          [f'About {sz[1] / BODY / 10:.1f} x {sz[0] / BODY / 10:.1f} cm. Bloom low on the pec, the vine runs up and out to',
           'the shoulder, with five small thorns and seven leaves (three at the bloom, four on the vine).',
           'Black line work, soft grey shading.'],
          2.6 * BODY, BODY, cm_small=3, cm_big=3)
    # heart (1x and 5x)
    h1 = tattoo_on_swatch(heart, 1.0, skin, pad_mm=6); h5 = tattoo_on_swatch(heart, 5.0, skin, pad_mm=6)
    hs = A2.render_layers(heart, 1.0, pad=0)[0].shape
    panel(h1, h5, 1320, 170, 'Heart outline (above the pubic hair, centred)',
          [f'About {hs[1] / BODY / 10:.1f} x {hs[0] / BODY / 10:.1f} cm. A plain outline, no fill,',
           'slightly heavier on the two lobes and thinner into the point.'],
          5.0 * BODY, BODY, cm_small=2, cm_big=3)
    # tally (1x and 2x), with 4 washable marker marks after the 12 inked ones
    t1 = tattoo_on_swatch(tally, 1.0, skin); t2 = tattoo_on_swatch(tally, 2.0, skin)
    ts = A2.render_layers(tally, 1.0, pad=0)[0].shape
    yb = 1000
    dr.text((40, yb), 'Tally marks (upper outer front of his left thigh)', font=f(30, True), fill=INKTXT)
    lines = [f'About {ts[1] / BODY / 10:.1f} x {ts[0] / BODY / 10:.1f} cm here (12 tattooed + 4 marker).',
             'Counted the Chinese five-stroke way:',
             'each full character is five marks.',
             'Black brush ink: the 12 tattooed marks',
             '(two full characters + two strokes).',
             'Blue-black washable marker: marks',
             'added later (4 shown).']
    for i, t in enumerate(lines):
        dr.text((40, yb + 40 + i * 28), t, font=f(22), fill=INKTXT)
    try:
        dr.text((40 + dr.textlength('Tally marks (upper outer front of his left thigh)', font=f(30, True)) + 14, yb - 6), '正', font=ImageFont.truetype(CJK, 40), fill=INKTXT)
    except Exception:
        pass
    ty = yb + 50 + 28 * len(lines)
    page.paste(Image.fromarray(t1), (40, ty))
    cm_bar(dr, 40, ty + t1.shape[0] + 6, BODY * 10, 3, f(16))
    dr.text((40, ty + t1.shape[0] + 44), 'actual size', font=f(18), fill=INKTXT)
    page.paste(Image.fromarray(t2), (40 + t1.shape[1] + 40, ty))
    cm_bar(dr, 40 + t1.shape[1] + 40, ty + t2.shape[0] + 6, 2 * BODY * 10, 3, f(16))
    dr.text((40 + t1.shape[1] + 40 + 3 * 2 * BODY * 10 + 16, ty + t2.shape[0] + 4), 'enlarged', font=f(18), fill=INKTXT)

    # jewellery
    jx = 1000
    dr.text((jx, yb), 'Tongue barbell (seen only when his mouth is open)', font=f(30, True), fill=INKTXT)
    for i, t in enumerate(['Straight bar about 1.6 mm thick and 16 mm long, a 6 mm polished silver ball at each end.',
                           'Left: from the side. Right: from above (only the top ball shows on the tongue).']):
        dr.text((jx, yb + 40 + i * 28), t, font=f(22), fill=INKTXT)
    en = 9
    tp = jewellery_panel('tongue', FACE, en, (560, 360))
    page.paste(Image.fromarray(tp), (jx, yb + 110))
    cm_bar(dr, jx, yb + 110 + 366, FACE * en * 10, 1, f(16))
    dr.text((jx + FACE * en * 10 + 16, yb + 110 + 364), f'enlarged {en}x from his face scale', font=f(18), fill=INKTXT)
    tsm = jewellery_panel('tongue', FACE, 1, (70, 50))
    page.paste(Image.fromarray(tsm), (jx + 600, yb + 110))
    dr.text((jx + 600, yb + 166), 'actual size', font=f(16), fill=INKTXT)

    ny = yb + 540
    dr.text((jx, ny), 'Nipple barbells (both, when he is undressed)', font=f(30, True), fill=INKTXT)
    for i, t in enumerate(['Horizontal straight bars, 1.6 mm thick, about 14 mm long,',
                           'a 4-5 mm polished silver ball on each side (half to two thirds of the nipple width),',
                           'the same silver as his navel ball. Dotted part of the bar sits inside. Jewellery only.']):
        dr.text((jx, ny + 40 + i * 28), t, font=f(22), fill=INKTXT)
    npn = jewellery_panel('nipple', BODY, 12, (760, 200))
    page.paste(Image.fromarray(npn), (jx, ny + 136))
    cm_bar(dr, jx, ny + 136 + 206, BODY * 12 * 10, 1, f(16))
    dr.text((jx + BODY * 12 * 10 + 16, ny + 136 + 204), 'enlarged 12x (his right one left, his left one right)', font=f(18), fill=INKTXT)
    nsm = jewellery_panel('nipple', BODY, 1, (90, 30))
    page.paste(Image.fromarray(nsm), (jx + 800, ny + 136))
    dr.text((jx + 800, ny + 170), 'actual size', font=f(16), fill=INKTXT)

    # hip swooshes (fix round 1): the art's visible part, my completion of the hidden part, the full figure beside them
    from detect import Frame
    F = load_rgb(FINAL); fr = Frame(F)
    sy = 2140
    dr.text((40, sy), 'Hip swooshes (one on each hip): already in his picture, but the belt hides their lower part', font=f(30, True), fill=INKTXT)
    for i, t in enumerate(['In the canon jeans the whole swoosh shows above the waistband, so the hidden lower part has to be drawn. That part is new: '
                           'I finished it two ways, A and B,',
                           'outlined in blue dashes. Both end a little above the waistband, with skin showing under them. Everything above the dashes '
                           'is his picture, kept as it is.',
                           'Pick A or B for each hip, or tell me the shape. My pick: his right hip B, his left hip A.']):
        dr.text((40, sy + 38 + i * 25), t, font=f(21), fill=INKTXT)
    zoom = 3.4
    fh = 760; fw = int(round(F.shape[1] * fh / F.shape[0]))
    fig = cv2.resize(F, (fw, fh), interpolation=cv2.INTER_AREA)
    k = fh / F.shape[0]
    py = sy + 122
    page.paste(Image.fromarray(fig), (40, py))
    dr.text((40, py + fh + 6), 'his whole picture (boxes: the two hips)', font=f(18), fill=INKTXT)
    px = 40 + fw + 40
    for j, (side, name) in enumerate((('R', 'His right hip (left of the picture)'), ('L', 'His left hip (right of the picture)'))):
        pans, (bx0, by0, bx1, by1) = swoosh_panels(F, fr, side, zoom)
        dr.rectangle([40 + bx0 * k - 3, py + by0 * k - 3, 40 + bx1 * k + 3, py + by1 * k + 3], outline=(40, 90, 230), width=3)
        yy = py + j * (pans[0].shape[0] + 70)
        dr.text((px, yy - 2), name, font=f(22, True), fill=INKTXT)
        xx = px
        for lab, im in zip(('as drawn in his picture', 'A: finished', 'B: finished'), pans):
            page.paste(Image.fromarray(im), (int(xx), int(yy + 30)))
            dr.text((xx, yy + 34 + im.shape[0]), lab, font=f(18), fill=INKTXT)
            xx += im.shape[1] + 22
        cm_bar(dr, xx + 6, yy + 30 + pans[0].shape[0] - 40, BODY * zoom * 10, 1, f(16))
        dr.text((xx + 6, yy + 30 + pans[0].shape[0] - 70), f'enlarged {zoom:g}x', font=f(18), fill=INKTXT)
    dr.text((40, PH - 60), 'Reminder: his nose hoop is on his RIGHT nostril (the left side of the picture), as the art shows. '
                           'Nothing here changes it.', font=f(24, True), fill=INKTXT)
    arr = np.array(page)
    save_png(arr, CANON, 'owner', 'O1_drafts.png')
    small = cv2.resize(arr, (PW // 2, PH // 2), interpolation=cv2.INTER_AREA)
    save_png(small, CANON, 'owner', 'O1_drafts_half.png')
    meta = dict(skin_swatch=list(skin), body_px_per_mm=BODY, face_px_per_mm=FACE,
                sizes_cm=dict(rose=[round(sz[1] / BODY / 10, 1), round(sz[0] / BODY / 10, 1)],
                              heart=[round(hs[1] / BODY / 10, 1), round(hs[0] / BODY / 10, 1)],
                              tally_12_plus_4=[round(ts[1] / BODY / 10, 1), round(ts[0] / BODY / 10, 1)]),
                rose_parts=dict(thorns=5, leaves=7, leaves_at_bloom=3, leaves_on_vine=4),
                swooshes=dict(shown='art crop + completions A and B on bare skin, full figure beside', default=A2.SWOOSH_DEFAULT),
                tongue_barbell_mm=dict(bar=1.6, length=16, balls=6), nipple_barbell_mm=dict(bar=1.6, length=14, balls=4.5),
                status='DRAFT, waiting for the owner')
    save_json(meta, CANON, 'owner', 'O1_drafts.json')
    print(meta)


if __name__ == '__main__':
    main()
