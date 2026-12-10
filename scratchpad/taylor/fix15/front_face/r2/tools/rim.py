"""Image-right hair rim to the comic's thin blue-grey rim band (shared by clothed and bare).
On the image-right the band inside the silhouette ink is near-white / very light cyan and 4-8 px wide; on the image-left it is
a ~5 px blue-grey band. Here every white/cyan band pixel within 5 px of the outer silhouette ink becomes RIM (a slightly
lighter blue-grey than the left's (185,198,208), since this is the lit side), 5-6.5 px is blended, and band pixels further in
take the local cream hair colour (normalized convolution of nearby cream pixels). The white highlight streak at y 160-196 is
only recoloured inside 5 px, never trimmed. The thin strand line that hugs the silhouette 2-3 px inside it at y 290-378
(a near-doubled stroke, like the one on the image-left) is filled with the rim colour. Rows 200-440 (no highlights) are rebuilt cleanly from the distance to the ink:
<= 5 px RIM, 5-6.5 px blend, 6.5-8 px non-cream leftovers -> cream."""
import numpy as np, cv2
from scipy import ndimage as ndi

RIM = np.array([192., 205., 215.])

def apply(a, box=(880, 88, 1005, 446)):
    a = a.astype(np.float32); out = a.copy()
    H, W = a.shape[:2]
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = a @ np.array([0.299, 0.587, 0.114])
    x0, y0, x1, y1 = box
    inb = np.zeros((H, W), bool); inb[y0:y1, x0:x1] = True
    greyish = (np.abs(R - 201) < 8) & (np.abs(G - 201) < 8) & (np.abs(B - 201) < 8)
    lab, n = ndi.label(greyish & inb)
    bgid = lab[300, 1000]
    bg = lab == bgid
    dark = L < 110
    outer = dark & ndi.binary_dilation(bg, np.ones((3, 3)), iterations=3) & inb
    d = ndi.distance_transform_edt(~outer)
    white = (L > 212) & (B >= R - 10) & (B > 190) & ~bg & inb
    band = white & (d <= 14)
    # keep only band parts connected to the near-ink zone
    lab2, n2 = ndi.label(band)
    near = band & (d <= 4)
    keep = np.unique(lab2[near]); keep = keep[keep > 0]
    band = np.isin(lab2, keep) | (white & (d <= 9))
    cream = (R - B > 35) & (L > 195) & (L < 235) & inb
    num = np.stack([cv2.GaussianBlur(a[..., c] * cream, (0, 0), 4) for c in range(3)], -1)
    den = cv2.GaussianBlur(cream.astype(np.float32), (0, 0), 4)[..., None]
    cf = num / np.maximum(den, 1e-4)
    yy = np.mgrid[0:H, 0:W][0]
    hl = (yy >= 160) & (yy <= 196)
    t = np.clip((d - 5.0) / 1.5, 0, 1)      # 0 -> rim, 1 -> cream
    t = np.where(hl, 0, t)
    tgt = RIM * (1 - t[..., None]) + cf * t[..., None]
    tgt = np.where(hl[..., None] & (d[..., None] > 6.5), a, tgt)
    # the anti-aliased pixel next to the ink keeps its darkness relation: blend by its whiteness
    wgt = np.clip((L - 200) / 40, 0, 1)
    m = band
    out[m] = a[m] * (1 - wgt[m][:, None]) + tgt[m] * wgt[m][:, None]
    # transition pixels just inside the band (mix of white band and cream): recompute as mix of new neighbours
    edge = ndi.binary_dilation(band, np.ones((3, 3))) & ~band & cream & inb & (d <= 16)
    out[edge] = (out[edge] + cf[edge]) / 2
    # the thin strand line hugging the silhouette 2-3 px inside it (y 290-380) is a near-doubled stroke: fill it with RIM
    xx = np.mgrid[0:H, 0:W][1]
    hug = (yy >= 290) & (yy <= 378) & (xx >= 940) & (xx <= 985) & (L < 175) & (d >= 1.5) & (d <= 5.5) & ~outer
    hug &= ndi.binary_dilation(band, np.ones((3, 3)), iterations=2)
    out[hug] = RIM
    # rows 200-440 (no highlights there): rebuild the band cleanly from the distance to the silhouette ink
    hair_side = ~bg & ~outer & inb & (xx >= 930) & (yy >= 200) & (yy <= 440)
    # inside = the side of the ink away from the background: pixels whose nearest bg is farther than their nearest ink
    dbg = ndi.distance_transform_edt(~bg)
    hair_side &= dbg > d
    z1 = hair_side & (d > 1.5) & (d <= 5.0)
    z2 = hair_side & (d > 5.0) & (d <= 6.5)
    z3 = hair_side & (d > 6.5) & (d <= 8.0) & ((R - B) < 35)
    aa = hair_side & (d <= 1.5) & (L > 150)
    out[z1] = RIM
    tt = ((d - 5.0) / 1.5)[z2][:, None]
    out[z2] = RIM * (1 - tt) + cf[z2] * tt
    out[z3] = cf[z3]
    out[aa] = (out[aa] + RIM) / 2
    return np.clip(out, 0, 255), dict(band_px=int(band.sum()), hug_px=int(hug.sum()), rebuilt=int((z1 | z2 | z3).sum()))
