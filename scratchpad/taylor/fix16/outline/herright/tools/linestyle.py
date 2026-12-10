#!/usr/bin/env python3
"""Per-row outline measurements on the outer silhouette (left = back contour, right = front contour).
Width = integrated ink coverage across the line, slope-corrected. Band = run of light low-saturation pixels just
inside the line. Prints per-segment medians and writes per-row CSV.
python3 linestyle.py IMAGE NAME OUTDIR
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

img = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(float)
name, out = sys.argv[2], sys.argv[3]
lum = img @ np.array([0.2126, 0.7152, 0.0722])
sat = img.max(2) - img.min(2)
dev = np.abs(img - np.array([202, 202, 203])).max(2)
lab, n = ndi.label(dev <= 4)
border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
bg = np.isin(lab, list(border))
INK = 15.0
rows = []
for y in range(455, 2400):
    figx = np.where(~bg[y])[0]
    if not len(figx):
        continue
    for side in ("L", "R"):
        if side == "L":
            x0 = figx.min()
            xs = np.arange(x0, min(x0 + 25, img.shape[1]))
        else:
            x0 = figx.max()
            xs = np.arange(x0, max(x0 - 25, 0), -1)
        L = lum[y, xs]
        # line = from edge until lum rises above 150 after having dipped below 80
        dipped = np.where(L < 80)[0]
        if not len(dipped):
            rows.append((y, side, x0, np.nan, np.nan, np.nan, np.nan))
            continue
        k = dipped[0]
        end = k
        while end < len(L) - 1 and L[end + 1] < 150:
            end += 1
        seg = L[: end + 2]
        cov = np.clip((202 - seg) / (202 - INK), 0, 1).sum()
        core = L[k:end + 1].min()
        # band: after line end, pixels with lum>170 and sat<30
        j = end + 1
        b0 = j
        while j < len(L) and lum[y, xs[j]] > 168 and sat[y, xs[j]] < 32:
            j += 1
        bw = j - b0
        bmax = lum[y, xs[b0:j]].max() if bw else np.nan
        rows.append((y, side, x0, cov, bw, core, bmax))
R = np.array([(r[0], 0 if r[1] == "L" else 1, r[2], r[3], r[4], r[5], r[6]) for r in rows], float)
# slope correction from edge x positions
for s in (0, 1):
    m = R[:, 1] == s
    x = ndi.gaussian_filter1d(R[m, 2], 3)
    slope = np.gradient(x)
    c = 1 / np.sqrt(1 + slope ** 2)
    R[m, 3] *= c
    R[m, 4] *= c
np.savetxt(f"{out}/{name}_linestyle.csv", R, delimiter=",", fmt="%.2f",
           header="y,side(0=L back,1=R front),x_edge,width,band_w,core_lum,band_max_lum")
segs = [(455, 640, "shoulder/hair"), (640, 900, "hair/arm | chest/belly"), (900, 1150, "arm,shorts/butt | belly,shorts"),
        (1150, 1310, "butt | thigh top"), (1310, 1560, "back thigh | front thigh"), (1560, 1800, "knee"),
        (1800, 2150, "calf | shin"), (2150, 2400, "heel/ankle | foot")]
for s in (0, 1):
    print("BACK contour (image-left)" if s == 0 else "FRONT contour (image-right)")
    for a, b, nm in segs:
        m = (R[:, 1] == s) & (R[:, 0] >= a) & (R[:, 0] < b)
        w = R[m, 3]; bw = R[m, 4]; bm = R[m, 6]
        ok = np.isfinite(w)
        dw = np.abs(np.diff(w[ok])) if ok.sum() > 2 else np.array([0])
        print(f"  y{a}-{b} {nm:32s} width p10/50/90 {np.nanpercentile(w,10):.2f}/{np.nanpercentile(w,50):.2f}/{np.nanpercentile(w,90):.2f}"
              f"  rowjump>1px {int((dw>1).sum())}  band p50 {np.nanmedian(bw):.1f} (p10 {np.nanpercentile(bw,10):.1f} p90 {np.nanpercentile(bw,90):.1f})"
              f"  band>=1px {np.mean(bw>=1):.2f}  band max-lum p50 {np.nanmedian(bm):.0f} white-streak(>208) {np.nanmean(bm>208):.2f}")
