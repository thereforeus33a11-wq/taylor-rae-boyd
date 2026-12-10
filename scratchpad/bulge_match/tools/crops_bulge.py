"""Review crops for Fix A (display set and outputs only).

Usage:
  python3 crops_bulge.py --before L.png --after OUT.png --hisright R.png --mask MASK.png --diff DIFF.png --outdir DIR
Writes DIR/bulge_before_after.jpg (1x, box 450,1050-1250,1650), DIR/bulge_before_after_zoom.jpg (3x, box
610,1150-770,1330, gamma 0.7 so the dark denim reads), DIR/bulge_crotch_after_pair.jpg (his-left after | his-right
mirrored, 1x) and DIR/bulge_diff_zoom.png (diff with the mask outline, 4x).
Panels: his-left as stored; his-right mirrored (x' = 1663 - x) so both face image-left.
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi


def crop(a, box, sc=1.0, gamma=1.0, resample=Image.LANCZOS):
    x0, y0, x1, y1 = box
    c = a[y0:y1, x0:x1].astype(float)
    if gamma != 1.0:
        c = 255.0 * (c / 255.0) ** gamma
    im = Image.fromarray(np.clip(np.round(c), 0, 255).astype(np.uint8))
    if sc != 1.0:
        im = im.resize((int(im.width * sc), int(im.height * sc)), resample)
    return im


def row(panels, labels, gap=8):
    h = max(p.height for p in panels)
    w = sum(p.width for p in panels) + gap * (len(panels) - 1)
    out = Image.new('RGB', (w, h + 22), (255, 255, 255))
    d = ImageDraw.Draw(out)
    x = 0
    for p, lab in zip(panels, labels):
        out.paste(p, (x, 22))
        d.text((x + 4, 5), lab, fill=(0, 0, 0))
        x += p.width + gap
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ('before', 'after', 'hisright', 'mask', 'diff', 'outdir'):
        ap.add_argument('--' + k, required=True)
    a = ap.parse_args()
    L0 = np.asarray(Image.open(a.before).convert('RGB'))
    L1 = np.asarray(Image.open(a.after).convert('RGB'))
    R = np.asarray(Image.open(a.hisright).convert('RGB'))[:, ::-1]
    M = np.asarray(Image.open(a.mask)) > 127
    D = np.asarray(Image.open(a.diff).convert('RGB'))
    labs = ['his-left BEFORE (display set)', 'his-left AFTER (final_bulge)', 'his-right, mirrored (display set)']

    box = (450, 1050, 1250, 1650)
    row([crop(L0, box), crop(L1, box), crop(R, box)], labs).save(a.outdir + '/bulge_before_after.jpg', quality=93)
    zb = (610, 1150, 770, 1330)
    row([crop(L0, zb, 3, 0.7), crop(L1, zb, 3, 0.7), crop(R, zb, 3, 0.7)],
        [s + ', 3x, gamma 0.7' for s in ('his-left BEFORE', 'his-left AFTER', 'his-right mirrored')]).save(
        a.outdir + '/bulge_before_after_zoom.jpg', quality=93)
    row([crop(L1, box), crop(R, box)], labs[1:]).save(a.outdir + '/bulge_crotch_after_pair.jpg', quality=93)
    # diff zoom: red = |change| x4, mask outline in cyan
    db = (640, 1165, 730, 1315)
    edge = M & ~ndi.binary_erosion(M)
    v = D.copy()
    v[edge] = (0, 200, 255)
    im = crop(v, db, 4, resample=Image.NEAREST)
    row([im], ['change x4 (red), mask edge (cyan), box x 640-730, y 1165-1315, 4x']).save(a.outdir + '/bulge_diff_zoom.png')
    print('crops written to', a.outdir)


if __name__ == '__main__':
    main()
