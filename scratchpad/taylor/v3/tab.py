"""Hide the visor's end tab under the side hair (her-right view): directional interpolation along the strand slant."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
x0, x1, y0, y1 = 755, 870, 255, 375
sub = im[y0:y1, x0:x1]; R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
maroon = (R > 70) & (G < 80) & (R > G + 40)
dark = sub.max(2) < 110
# the hair lock's long outline passes along the tab's right side: fit it from dark pixels above/below the tab
yy, xx = np.mgrid[y0:y1, x0:x1]
cand = dark & (xx > 818) & (xx < 862) & ((yy < 268) | (yy > 356))
cy_, cx_ = yy[cand], xx[cand]
coef = np.polyfit(cy_, cx_, 2)
lockx = np.polyval(coef, yy)
lock = dark & (np.abs(xx - lockx) < 4.5)
near = cv2.dilate(maroon.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
M = maroon | (near & ~lock & (dark | (sub.mean(2) < 200) & ~((sub.max(2) - sub.min(2)) > 30)))
M &= ~lock
M = cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool) & ~lock
lockzone = cv2.dilate(lock.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
M = (cv2.dilate(M.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~lockzone) | M
print("tab px", int(M.sum()), "lock px", int(lock.sum()))
d = np.array([-0.5, 0.866]); d /= np.linalg.norm(d)   # strand direction (dx, dy): down and toward the back
out = sub.copy()
H, W = M.shape
for (r, c) in zip(*np.where(M)):
    ends = []
    for sgn in (1, -1):
        t = 0.0
        while True:
            t += 0.5
            xf, yf = c + sgn * d[0] * t, r + sgn * d[1] * t
            xi, yi = int(round(xf)), int(round(yf))
            if not (0 <= xi < W and 0 <= yi < H): ends.append(None); break
            if lock[yi, xi]: ends.append(None); break          # the lock outline is a barrier
            if not M[yi, xi]:
                # step 2 px further to skip antialiasing
                xj, yj = int(round(xf + sgn * d[0] * 2)), int(round(yf + sgn * d[1] * 2))
                if 0 <= xj < W and 0 <= yj < H and not M[yj, xj] and not lockzone[yj, xj]: xi, yi = xj, yj
                ends.append((t, sub[yi, xi])); break
    ends = [e for e in ends if e is not None]
    if len(ends) == 2:
        (ta, ca), (tb, cb) = ends
        out[r, c] = (ca * tb + cb * ta) / (ta + tb)
    elif ends:
        out[r, c] = ends[0][1]
blur = cv2.GaussianBlur(out, (0, 0), 1.2)
w = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 0.8)[..., None]
out = out * (1 - w) + blur * w
im[y0:y1, x0:x1] = out
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(dst)
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).crop((720, 220, 900, 420)).resize((720, 800), Image.LANCZOS).save(dst.replace(".png", "_tab.png"))
