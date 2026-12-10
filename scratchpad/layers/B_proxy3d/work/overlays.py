"""Overlays on COPIES of the views (sources are only read). NOT CANON."""
from final_anchors import *

A = json.load(open(OUT + 'anchors.json'))['anchors']
OV = OUT + 'overlays/'
GCOL = {'face': (230, 40, 200), 'ear': (255, 140, 0), 'neck': (0, 200, 230), 'chest': (255, 40, 40),
        'body': (250, 220, 0), 'limb': (40, 210, 60)}
BANNER = 'NOT CANON - study overlay (route B, 3D proxy)'


def outline(mask):
    return mask & ~ndimage.binary_erosion(mask, iterations=2)


def draw_marks(im, vk, s, x0=0, y0=0, labels=True, show_frontlift=True):
    d = ImageDraw.Draw(im)
    for name, a in A.items():
        if 'views' not in a or vk not in a['views']: continue
        col = GCOL.get(a['group'], (255, 255, 255))
        e = a['views'][vk]
        pu, pv = e['pred']
        P = ((pu - x0) * s, (pv - y0) * s)
        dr = e.get('drawn')
        r = max(3, int(6 * s))
        if dr not in (None, 'hidden') and dr[0] is not None:
            D = ((dr[0] - x0) * s, (dr[1] - y0) * s)
            d.line([P, D], fill=col, width=max(1, int(2 * s)))
            k = r + 1
            for w, c in ((3, (0, 0, 0)), (1, (255, 255, 255))):
                d.line([(D[0] - k, D[1] - k), (D[0] + k, D[1] + k)], fill=c, width=w)
                d.line([(D[0] - k, D[1] + k), (D[0] + k, D[1] - k)], fill=c, width=w)
        elif dr not in (None, 'hidden') and dr[0] is None:  # row only (choker)
            Dy = (dr[1] - y0) * s
            d.line([(P[0] - 3 * r, Dy), (P[0] + 3 * r, Dy)], fill=(255, 255, 255), width=1)
        if e.get('visible', True):
            d.ellipse([P[0] - r, P[1] - r, P[0] + r, P[1] + r], fill=col, outline=(0, 0, 0))
        else:
            d.ellipse([P[0] - r, P[1] - r, P[0] + r, P[1] + r], outline=col, width=max(1, int(2 * s)))
        if show_frontlift and vk in ('hisleft', 'hisright', 'back'):
            P0 = a['P_front_lift_only']
            pu0, pv0, _ = project(P0, YAW[vk])
            if abs(pu0 - pu) > 4:
                Q = ((pu0 - x0) * s, (pv0 - y0) * s)
                d.rectangle([Q[0] - r, Q[1] - r, Q[0] + r, Q[1] + r], outline=col, width=1)
        if labels:
            txt = name
            if 'd' in e and e['d'][1] is not None:
                txt += f" du={e['d'][0]} dv={e['d'][1]}"
            d.text((P[0] + r + 2, P[1] - r - 2), txt, fill=(0, 0, 0))
    # choker ring
    ring = A['choker_ring']['points_XYZphi']
    th = YAW[vk]
    pts = []
    for X, Y, Z, phi in ring:
        u, v, dep = project([X, Y, Z], th)
        pts.append(((u - x0) * s, (v - y0) * s, dep))
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        vis = (p[2] + q[2]) / 2 >= -5  # crude: front half of the ring toward this camera
        if vis: d.line([p[:2], q[:2]], fill=GCOL['neck'], width=max(1, int(2 * s)))


def legend(im):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 30], fill=(255, 255, 255))
    d.text((4, 2), BANNER, fill=(200, 0, 0))
    d.text((4, 16), 'dot = proxy anchor (hollow = proxy says hidden); square = front-only lift; X = where this drawing puts it; cyan = proxy outline', fill=(0, 0, 0))


def full_view(vk, s=0.5, src=None):
    im = img(src or vk).copy()
    a = np.asarray(im).copy()
    if vk in DM:
        P = np.isfinite(DM[vk])
        a[outline(P)] = (0, 220, 255)
    im = Image.fromarray(a)
    x0, x1 = 150, 1514
    im = im.crop((x0, 0, x1, H)).resize((int((x1 - x0) * s), int(H * s)), Image.LANCZOS)
    draw_marks(im, vk, s, x0=x0, y0=0, labels=False)
    legend(im)
    return im


def zoom(vk, box, s=1.5, src=None):
    im = img(src or vk).crop(box)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    draw_marks(im, vk, s, x0=box[0], y0=box[1], labels=True)
    legend(im)
    return im


if __name__ == '__main__':
    tiles = [full_view(k) for k in ('front', 'hisleft', 'back', 'hisright')]
    S2 = Image.new('RGB', (sum(t.width for t in tiles) + 15, tiles[0].height), 'white'); x = 0
    for t in tiles: S2.paste(t, (x, 0)); x += t.width + 5
    S2.save(OV + 'all_views_anchors.png')
    for k in ('front', 'hisleft', 'back', 'hisright'):
        full_view(k).save(OV + f'{k}_anchors.png')
    zoom('hisleft', (600, 260, 1000, 560)).save(OV + 'hisleft_head_zoom.png')
    zoom('hisright', (680, 240, 1060, 560)).save(OV + 'hisright_head_zoom.png')
    zoom('back', (600, 260, 1060, 560)).save(OV + 'back_head_zoom.png')
    zoom('front', (640, 280, 1040, 560)).save(OV + 'front_head_zoom.png')
    print('ok')
