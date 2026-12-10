"""s9_comp.py - final composite into v14: our head inside the v16 allowed_mask, v14 byte-identical everywhere else.
The mask is widened only for the hair outline at the two lower hair junctions (where v15face's own hair flare already
ran past the mask: pixels v15face changed outside the mask inside the two junction boxes). Clothed: the shirt patch
under the left junction is refilled from v14's shirt. Bare: the collar-tan band at the bottom of the mask is eased
into v14's (r1 had a hard rectangular seam there).
Usage: s9_comp.py KIND OURS.png OUT.png OUTMASK.png
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
MASK = os.path.join(T, 'fix16', 'front', 'measure', 'allowed_mask.png')


def run(kind, ours_p, out_p, mask_out):
    v14 = np.asarray(Image.open(os.path.join(T, 'fix14', 'front', f'{kind}_v14.png')).convert('RGB'))
    r1 = np.asarray(Image.open(os.path.join(T, 'fix15', 'front_face', f'{kind}_v15face.png')).convert('RGB')).astype(int)
    o = dr.load_rgb(ours_p)
    M = np.asarray(Image.open(MASK).convert('L')) > 127
    H, W = M.shape
    yy, xx = np.mgrid[0:H, 0:W]
    d = (np.abs(r1 - v14.astype(int)).max(2) > 0) & ~M
    box = np.zeros_like(M)
    box[380:476, 558:706] = True          # left lower hair junction (incl. v14 hair tip over the collar)
    box[405:456, 912:1042] = True         # right lower hair junction
    Wm = M | (d & box)
    Wm |= ndi.binary_dilation(d & box, iterations=1) & box & (np.abs(np.rint(o).astype(int) - v14.astype(int)).max(2) > 0)
    res = o.copy()
    v = v14.astype(np.float64)
    if kind == 'bare':
        a = np.clip((yy - 440) / 12.0, 0, 1) * np.clip((xx - 668) / 6.0, 0, 1) * np.clip((942 - xx) / 6.0, 0, 1)
        Y = dr.luma(o)
        hair = (o[..., 1] > 0.8 * o[..., 0]) & (Y > 120)
        hair = ndi.binary_dilation(hair, iterations=2) & (yy < 456)
        a = a * (1 - ndi.gaussian_filter(hair.astype(np.float64), 1.0))
        a = a * M
        res = res * (1 - a[..., None]) + v * a[..., None]
    # below the hair (collar / shirt / shoulders) the widened pixels take v15face's own repair unchanged
    low = Wm & ~M & (yy >= 450)
    res[low] = r1[low]
    out = np.where(Wm[..., None], np.clip(np.rint(res), 0, 255).astype(np.uint8), v14)
    Image.fromarray(out).save(out_p)
    Image.fromarray((Wm * 255).astype(np.uint8)).save(mask_out)
    return out


if __name__ == '__main__':
    run(*sys.argv[1:5])
