"""s3_reink.py KIND - re-ink the soft r1 lines (hair strands, outline, lock, jaw, nose line) with reink_ls."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl, reink_ls

WORK = os.path.join(cl.F17, 'C', 'work')


def zone_for(lab):
    ink = lab == 11
    eyes = ndi.binary_dilation(np.isin(lab, [5, 6, 7]), iterations=7)
    brow = ndi.binary_dilation(lab == 8, iterations=3)
    mouth = ndi.binary_dilation(lab == 9, iterations=3)
    shadow = ndi.binary_dilation(lab == 12, iterations=1)
    z = ndi.binary_dilation(ink | (lab == 10), iterations=2) & ~eyes & ~brow & ~mouth & ~shadow
    allowed = cl.load_rgb(os.path.join(cl.F17, 'prep', 'allowed_mask_v16.png'))[..., 0] > 127
    return z & allowed


if __name__ == '__main__':
    kind = sys.argv[1]
    img = cl.load_rgb(os.path.join(WORK, 's2_%s_result.png' % kind))
    lab = np.asarray(Image.open(os.path.join(WORK, 's1_%s_labels.png' % kind)))
    z = zone_for(lab)
    out, C = reink_ls.reink(img, z)
    cl.save_rgb(os.path.join(WORK, 's3_%s.png' % kind), out)
    np.save(os.path.join(WORK, 's3_%s_cov.npy' % kind), C)
    print('zone px', int(z.sum()))
