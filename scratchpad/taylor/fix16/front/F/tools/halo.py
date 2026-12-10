"""halo.py - light halo pixels on the outer side of the head silhouette.
A halo pixel lies in the outer background region (grey, connected to the crop's top corners),
is brighter than the background by more than 6 levels, and is within 2 px of dark ink."""
import sys, os
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import load, luma, mask

BOX = (619, 0, 1023, 486)


def halo_mask(a):
    x0, y0, x1, y1 = BOX
    s = a[y0:y1, x0:x1]
    Y = luma(s)
    sat = s.max(-1) - s.min(-1)
    greyish = (np.abs(s - 201.4).max(-1) <= 10) | ((sat < 12) & (Y > 196))
    lab, n = ndi.label(greyish)
    seeds = set(lab[0, :5].tolist() + lab[0, -5:].tolist() + lab[:5, 0].tolist() + lab[:5, -1].tolist()) - {0}
    outer = np.isin(lab, list(seeds))
    ink = Y < 90
    h = outer & (Y > 201.4 + 6) & ndi.binary_dilation(ink, iterations=2) & mask()[y0:y1, x0:x1]
    return h


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, int(halo_mask(load(p)).sum()))
