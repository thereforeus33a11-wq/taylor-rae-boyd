#!/usr/bin/env python3
"""Independent tan repaint (reviewer's own; does NOT use the tool's zone masks or colour model).
- untanned skin found by my own G/R test on the bare image; tee part = above the view's y_tee_split,
  denim part = below it
- tee skin -> MED by an additive shift in CIE Lab (not the tool's log-RGB model), with a ONE-SIDED SOFT
  edge W px wide into the tee zone from every real tan line (the tan reaches under the sleeve/hem: L3)
- denim skin -> PALE_R by an additive Lab shift, crisp (1 px blur)
- the clothed image gets the same change where it equals the bare image
usage: indep_repaint.py view clothed bare out_dir W med_hex
"""
import json
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

view, cp, bp, out, W, med_hex = sys.argv[1:7]
W = float(W)
F = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
vj = json.load(open("%s/maps/%s.json" % (F, view)))
ysplit = vj["landmarks"]["y_tee_split"]
c = np.asarray(Image.open(cp).convert("RGB")).copy()
b = np.asarray(Image.open(bp).convert("RGB")).copy()
H, Wd = b.shape[:2]
a = b.astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
lum = 0.299 * R + 0.587 * G + 0.114 * B
gr = G / (R + 1e-3)
skin = (R > G) & (G > B) & (R - B > 25) & (lum > 95) & (gr < 0.885)
br = B / (R + 1e-3)
pale = skin & (gr > 0.745) & (gr < 0.865) & (br > 0.655)
pale = cv2.morphologyEx(pale.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
n, lab, st, _ = cv2.connectedComponentsWithStats(pale.astype(np.uint8), 8)
keep = st[:, 4] >= 400
keep[0] = False
pale = keep[lab]
tan = skin & ~pale & (gr <= 0.745)
yy = np.mgrid[0:H, 0:Wd][0]
same_ = np.abs(c.astype(int) - b.astype(int)).max(-1) <= 2
near_hidden = cv2.dilate((pale & ~same_).astype(np.uint8), np.ones((29, 29), np.uint8)).astype(bool)
tee = pale & (yy < ysplit) & near_hidden
den = pale & (yy >= ysplit) & near_hidden
# real tan lines: tan pixels touching tee-pale pixels directly
line_src = tan & cv2.dilate(tee.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
d_in = ndi.distance_transform_edt(~line_src)


def lab_of(rgb):
    x = np.array(rgb, np.float32).reshape(1, 1, 3) / 255.0
    return cv2.cvtColor(x, cv2.COLOR_RGB2LAB)[0, 0]


pale_art = lab_of((0xF7, 0xD2, 0xB7))
med = lab_of(tuple(int(med_hex[i:i + 2], 16) for i in (0, 2, 4)))
tanl = lab_of((0xE3, 0xA0, 0x88))
paler = lab_of((0xF8, 0xC5, 0xB5))
d_med, d_tan, d_pr = med - pale_art, tanl - pale_art, paler - pale_art
labimg = cv2.cvtColor(a / 255.0, cv2.COLOR_RGB2LAB)
s = np.clip(d_in / max(W, 1), 0, 1)
s = s * s * (3 - 2 * s)                      # smoothstep 0 at the tan line -> 1 at W
wt = cv2.GaussianBlur(tee.astype(np.float32), (0, 0), 1.0)
shift_tee = d_med[None, None, :] + (d_tan - d_med)[None, None, :] * (1 - s)[..., None]
wd = cv2.GaussianBlur(den.astype(np.float32), (0, 0), 1.0)
new = labimg + shift_tee * wt[..., None] + d_pr[None, None, :] * wd[..., None]
rgb = np.clip(cv2.cvtColor(new.astype(np.float32), cv2.COLOR_LAB2RGB) * 255.0, 0, 255)
b2 = np.where(((wt > 0) | (wd > 0))[..., None], np.round(rgb), a).astype(np.uint8)
same = np.abs(c.astype(int) - b.astype(int)).max(-1) <= 2
c2 = c.copy()
sel = same & ((wt > 0) | (wd > 0))
# apply the same per-pixel colour change to the clothed pixel
ratio = (b2.astype(np.float32) + 0.5) / (b.astype(np.float32) + 0.5)
c2[sel] = np.clip(np.round(c[sel].astype(np.float32) * ratio[sel]), 0, 255).astype(np.uint8)
Image.fromarray(b2).save("%s/%s_bare_rp.png" % (out, view))
Image.fromarray(c2).save("%s/%s_clothed_rp.png" % (out, view))
np.save("%s/%s_rp_din.npy" % (out, view), np.where(tee, d_in, -1).astype(np.float32))
np.save("%s/%s_rp_tee.npy" % (out, view), tee)
print(view, "tee px", int(tee.sum()), "denim px", int(den.sum()), "line src px", int(line_src.sum()),
      "changed bare", int(np.any(b2 != b, -1).sum()), "clothed", int(np.any(c2 != c, -1).sum()))
