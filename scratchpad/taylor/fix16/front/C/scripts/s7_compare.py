"""Step 7: compare sheets and guide overlays.
compare_head_{clothed,bare}.png : 3x head close-ups, v14 | C (v16face) | v15face (nearest-neighbour, no smoothing)
compare_whole.png               : whole figure, clothed row and bare row, v14 | C | v15face
guides_{clothed,bare}.png       : 3x head with centre line x 800, eye line (iris centres),
                                  mouth line, and the image-right jaw outline mirrored onto
                                  the image-left (yellow dots); v14 with the same guides on the left."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from PIL import ImageFont
import geom

OUT = {'clothed': os.path.join(C, 'clothed_v16face.png'), 'bare': os.path.join(C, 'bare_v16face.png')}
REF = {'clothed': (V14C, V15C), 'bare': (V14B, V15B)}


def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def panel(path, box, k, label):
    im = Image.open(path).convert('RGB').crop(box)
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    band = Image.new('RGB', (im.width, 44), (24, 24, 24))
    d = ImageDraw.Draw(band)
    d.text((12, 8), label, fill=(240, 240, 240), font=font(26))
    out = Image.new('RGB', (im.width, im.height + 44), (24, 24, 24))
    out.paste(band, (0, 0)); out.paste(im, (0, 44))
    return out


def row(panels, gap=8):
    W_ = sum(p.width for p in panels) + gap * (len(panels) - 1)
    H_ = max(p.height for p in panels)
    out = Image.new('RGB', (W_, H_), (60, 60, 60))
    x = 0
    for p in panels:
        out.paste(p, (x, 0)); x += p.width + gap
    return out


def guides(path, k, box, label, lm):
    x0, y0, x1, y1 = box
    im = Image.open(path).convert('RGB').crop(box)
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    d = ImageDraw.Draw(im)
    P = lambda x, y: ((x - x0 + 0.5) * k - 0.5, (y - y0 + 0.5) * k - 0.5)
    # centre line
    d.line([P(AXIS, y0), P(AXIS, y1)], fill=(255, 0, 255), width=2)
    # eye line through the measured iris centres
    (lx, ly), (rx, ry) = lm['iris_L'], lm['iris_R']
    d.line([P(x0, ly), P(x1, ry)], fill=(0, 220, 255), width=2)
    for (cx, cy) in ((lx, ly), (rx, ry)):
        a, b = P(cx, cy)
        d.ellipse([a - 6, b - 6, a + 6, b + 6], outline=(0, 220, 255), width=2)
    # mouth line
    (mlx, mly), (mrx, mry) = lm['mouth']
    d.line([P(mlx, mly), P(mrx, mry)], fill=(0, 255, 120), width=2)
    # jaw mirror: image-right skin-side outline (measured from pixels), mirrored
    for (x, y) in lm['jawR']:
        a, b = P(x, y)
        d.ellipse([a - 3, b - 3, a + 3, b + 3], fill=(255, 140, 0))
        a, b = P(1600 - x, y)
        d.ellipse([a - 3, b - 3, a + 3, b + 3], fill=(255, 230, 0))
    band = Image.new('RGB', (im.width, 44), (24, 24, 24))
    ImageDraw.Draw(band).text((12, 8), label, fill=(240, 240, 240), font=font(24))
    out = Image.new('RGB', (im.width, im.height + 44), (24, 24, 24))
    out.paste(band, (0, 0)); out.paste(im, (0, 44))
    return out


def measure(path):
    """iris centres (teal colour centroid), mouth ends (dark run on the mouth
    row band), image-right outline (skin-side ink edge per row)."""
    I = load(path); Y = luma(I)
    lm = {}
    for nm, (a, b) in (('iris_L', (715, 790)), ('iris_R', (810, 885))):
        sub = I[252:292, a:b]
        m = (sub[..., 1] > sub[..., 0] + 40) & (sub[..., 2] > sub[..., 0] + 30)
        ys, xs = np.nonzero(m)
        lm[nm] = (float(xs.mean() + a), float(ys.mean() + 252))
    # mouth: darkest row band 345-368 inside x 760-850
    sub = Y[345:368, 760:850]
    dk = sub < 110
    ys, xs = np.nonzero(dk)
    if len(xs):
        lm['mouth'] = ((float(xs.min() + 760), float(ys[xs.argmin()] + 345)),
                       (float(xs.max() + 760), float(ys[xs.argmax()] + 345)))
    else:
        lm['mouth'] = ((780, 356), (820, 356))
    jaw = []
    for y in range(300, 405, 6):
        # start the walk a little inside the expected outline, past the freckles
        for dd in range(max(4, int(geom.half(y)) - 14), 140):
            x = int(AXIS + dd)
            if Y[y, x] < 90 and Y[y, x + 1] < 90:
                jaw.append((x - 0.5, y)); break
    lm['jawR'] = jaw
    return lm


if __name__ == '__main__':
    HB = (630, 70, 970, 460)
    for nm in ('clothed', 'bare'):
        v14, v15 = REF[nm]
        sheet = row([panel(v14, HB, 3, 'v14 (%s)' % nm), panel(OUT[nm], HB, 3, 'C: %s_v16face' % nm),
                     panel(v15, HB, 3, 'v15face (%s)' % nm)])
        sheet.save(os.path.join(C, 'compare_head_%s.png' % nm))
        GB = (660, 190, 940, 450)
        g = row([guides(v14, 3, GB, 'v14 %s: guides' % nm, measure(v14)),
                 guides(OUT[nm], 3, GB, 'C %s: guides' % nm, measure(OUT[nm]))])
        g.save(os.path.join(C, 'guides_%s.png' % nm))
    # whole figure
    WB = (0, 0, 1696, 2528)
    k = 0.36
    def small(p, label):
        im = Image.open(p).convert('RGB')
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        band = Image.new('RGB', (im.width, 40), (24, 24, 24))
        ImageDraw.Draw(band).text((10, 7), label, fill=(240, 240, 240), font=font(22))
        out = Image.new('RGB', (im.width, im.height + 40)); out.paste(band, (0, 0)); out.paste(im, (0, 40))
        return out
    r1 = row([small(V14C, 'v14 clothed'), small(OUT['clothed'], 'C clothed_v16face'), small(V15C, 'v15face clothed')])
    r2 = row([small(V14B, 'v14 bare'), small(OUT['bare'], 'C bare_v16face'), small(V15B, 'v15face bare')])
    whole = Image.new('RGB', (max(r1.width, r2.width), r1.height + r2.height + 8), (60, 60, 60))
    whole.paste(r1, (0, 0)); whole.paste(r2, (0, r1.height + 8))
    whole.save(os.path.join(C, 'compare_whole.png'))
    print('ok')
