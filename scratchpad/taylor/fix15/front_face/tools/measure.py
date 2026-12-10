"""Measure head straightness on images in the 800x800 crop frame (crop x0=400 in the full image, so full x = crop x + 400).
python measure.py img1 img2 ...
Prints: iris centres, eye-line angle (deg), eye-mid x, inter-iris distance, gaze offsets, mouth x, chin x/y, mirror-symmetry IoU."""
import sys
import cv2, numpy as np


def comps(mask, minarea=30):
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    return sorted([(st[i, 4], cen[i], st[i]) for i in range(1, n) if st[i, 4] >= minarea], key=lambda t: -t[0])


def measure(path):
    im = cv2.imread(path)[:, :, ::-1].astype(int)
    if im.shape[:2] != (800, 800):
        im = cv2.resize(im.astype(np.uint8), (800, 800), interpolation=cv2.INTER_AREA).astype(int)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    aqua = (G - R > 70) & (B - R > 70) & (G > 150)
    aqua[:120] = 0; aqua[460:] = 0
    # close the star holes
    aq = cv2.morphologyEx(aqua.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    c = comps(aq, 40)[:2]
    if len(c) < 2:
        return {"err": "irises not found"}
    c = sorted(c, key=lambda t: t[1][0])
    (aL, cL, sL), (aR, cR, sR) = c
    ang = float(np.degrees(np.arctan2(cR[1] - cL[1], cR[0] - cL[0])))
    mid = (cL + cR) / 2; ipd = float(np.hypot(*(cR - cL)))
    lum = 0.3 * R + 0.59 * G + 0.11 * B
    # gaze: sclera (white, low sat) on the iris rows within the eye
    white = (lum > 215) & (np.abs(R - B) < 25) & (np.abs(R - G) < 25)
    gz = []
    for (a, cc, st) in [(aL, cL, sL), (aR, cR, sR)]:
        x0, y0, w, h = st[:4]
        rows = slice(int(cc[1] - h * 0.3), int(cc[1] + h * 0.3) + 1)
        band = white[rows, max(0, x0 - int(0.45 * ipd)): x0 + w + int(0.45 * ipd)]
        cols = np.where(band.sum(0) > 0)[0] + max(0, x0 - int(0.45 * ipd))
        left = cols[cols < x0]; right = cols[cols > x0 + w]
        lw = (x0 - left.min()) if len(left) else 0
        rw = (right.max() - (x0 + w)) if len(right) else 0
        gz.append((int(lw), int(rw), round((rw - lw) / max(1, (lw + rw + w)), 3)))
    # mouth: dark stroke below eyes
    ink = lum < 90
    y0, y1 = int(mid[1] + 0.55 * ipd), int(mid[1] + 1.15 * ipd)
    x0, x1 = int(mid[0] - 0.45 * ipd), int(mid[0] + 0.45 * ipd)
    sub = ink[y0:y1, x0:x1].copy()
    cm = comps(sub, 8)
    mouth = None
    for a, cc, st in cm:
        if st[2] > 1.8 * st[3] and st[2] > 0.12 * ipd:  # wide, flat stroke
            mouth = (round(float(cc[0] + x0), 1), round(float(cc[1] + y0), 1), int(st[2])); break
    # chin: lowest skin pixel of the face region connected under the mouth, at the face's centre +- 0.6 ipd
    skin = (R > 150) & (R - B > 50) & (G > 90) & (lum < 200)
    chin = None
    if mouth:
        my = int(mouth[1])
        colrange = range(int(mid[0] - 0.6 * ipd), int(mid[0] + 0.6 * ipd))
        best = None
        for x in colrange:
            y = my
            while y < 790 and not ink[y, x]:
                y += 1
            if best is None or y > best[1]:
                best = (x, y)
        # the chin vertex: average x of columns within 2 px of the max
        ys = []
        for x in colrange:
            y = my
            while y < 790 and not ink[y, x]:
                y += 1
            ys.append((x, y))
        ymax = max(y for x, y in ys)
        xs = [x for x, y in ys if y >= ymax - 2]
        chin = (round(float(np.mean(xs)), 1), int(ymax))
    # mirror symmetry of ink lines in the face box around x = mid
    yA, yB = int(mid[1] - 0.45 * ipd), int(mid[1] + 1.5 * ipd)
    hw = int(0.95 * ipd)
    cx = int(round(mid[0]))
    box = ink[yA:yB, cx - hw: cx + hw]
    fl = box[:, ::-1]
    d = lambda m: cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    sym = float((box & d(fl)).sum() / max(1, box.sum()))
    return {"irisL": [round(float(cL[0]), 1), round(float(cL[1]), 1), int(aL)], "irisR": [round(float(cR[0]), 1), round(float(cR[1]), 1), int(aR)],
            "eye_angle": round(ang, 2), "eye_mid_x": round(float(mid[0]), 1), "eye_y": round(float(mid[1]), 1), "ipd": round(ipd, 1),
            "gaze(lw,rw,off)": gz, "mouth": mouth, "chin": chin, "sym": round(sym, 3)}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = measure(p)
        print(p.split("/")[-1][:46].ljust(46), r)
