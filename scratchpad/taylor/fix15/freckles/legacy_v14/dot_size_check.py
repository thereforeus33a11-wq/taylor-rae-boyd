#!/usr/bin/env python3
"""Dot-size decision sheet: the comic crescent (dbcb6747) scaled to turnaround size next to the back
view's clothed crescent rendered with the calibrated sizes x0.75, x1.0 (chosen) and x1.3, at 1x and 3x.
Writes demo/calibration_dot_size_1x.png and _3x.png and prints the 1x detector numbers of each panel."""
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles14 as F  # noqa: E402
from make_demos import FIX13, comic_at_turnaround, panel_row  # noqa: E402

BOX = (560, 1040, 830, 1240)          # back view, her-left crescent
REF = (140, 80, 410, 280)             # dbcb6747 at turnaround scale, same size


def main():
    view = F.load_view("back")
    c = F.load_rgb(os.path.join(FIX13, "back", "clothed_v13.png"))
    b = F.load_rgb(os.path.join(FIX13, "back", "bare_v13.png"))
    cc, cb, _, _ = F.erase_view(view, c, b)
    masks = F.view_masks(cc, cb, view, F.no_dot_polys(view))
    a = view["areas"]["butt_herleft"]
    dens = F.area_density(a, cb.shape[:2])
    x0, y0, x1, y1 = BOX
    ref = comic_at_turnaround("dbcb6747")[REF[1]:REF[3], REF[0]:REF[2]]
    tiles = [("comic dbcb @0.621", ref)]
    cres = F.view_regions(view, cb.shape[:2], masks)["butt_herleft:crescent"] & masks["vis_clothed"]
    for sc in (0.75, 1.0, 1.3):
        D = F.sample_dots(dens, int(a["seed"]), kind="butt", size_scale=sc)
        out, _, _ = F.render(cc, D, masks["vis_clothed"], masks["tan"], return_layers=True)
        det = F.detect_dots(out, cres, 8, 6)
        print("size x%.2f: visible %d (%.1f / 50x50), d median %.2f, contrast median %.1f" % (
            sc, len(det), len(det) / cres.sum() * 2500, np.median([d["d"] for d in det]),
            np.median([d["contrast"] for d in det])))
        tiles.append(("size x%.2f%s" % (sc, " (chosen)" if sc == 1.0 else ""), out[y0:y1, x0:x1]))
    for k in (1, 3):
        F.save_rgb(panel_row(tiles, k), os.path.join(HERE, "demo", "calibration_dot_size_%dx.png" % k))


if __name__ == "__main__":
    main()
