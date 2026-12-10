"""Paint a white four-point concave star into each glowing iris of the Nano 2.1 front."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw

src, dst = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
H, W = im.shape[:2]
SS = 8

def star_alpha(cx, cy, left, right, up, down, pinch=0.16, rot=0.0):
    """Alpha mask of a four-point star with concave sides, antialiased by 8x supersampling."""
    pts = []
    tips = [(-left, 0), (0, -up), (right, 0), (0, down)]
    for i in range(4):
        p0 = np.array(tips[i], float); p1 = np.array(tips[(i + 1) % 4], float)
        ctrl = (p0 + p1) * pinch  # pulled toward the centre -> concave side
        for t in np.linspace(0, 1, 40, endpoint=False):
            q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * ctrl + t ** 2 * p1
            pts.append(q)
    pts = np.array(pts)
    c, s = np.cos(rot), np.sin(rot)
    pts = pts @ np.array([[c, s], [-s, c]])
    x0, y0 = int(cx - 30), int(cy - 30)
    big = Image.new("L", (60 * SS, 60 * SS), 0)
    ImageDraw.Draw(big).polygon([((px + cx - x0) * SS, (py + cy - y0) * SS) for px, py in pts], fill=255)
    small = np.array(big.resize((60, 60), Image.LANCZOS)).astype(np.float32) / 255
    a = np.zeros((H, W), np.float32); a[y0:y0 + 60, x0:x0 + 60] = small
    return a

def iris_mask(cx, cy):
    sub = im[cy - 26:cy + 27, cx - 26:cx + 27]
    aqua = (sub[..., 1] > 120) & (sub[..., 2] > 110) & (sub[..., 0] < 200) & (sub[..., 1] > sub[..., 0] + 40)
    yy, xx = np.mgrid[-26:27, -26:27]
    aqua |= (xx ** 2 + yy ** 2 < 8 ** 2)
    aqua = cv2.morphologyEx(aqua.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = np.zeros((H, W), np.float32); m[cy - 26:cy + 27, cx - 26:cx + 27] = aqua
    return cv2.GaussianBlur(m, (3, 3), 0.7)

out = im.copy()
for cx, cy, sc in [(790, 368, 1.0), (913, 368, 0.92)]:
    m = iris_mask(cx, cy)
    a = star_alpha(cx + 0.5, cy + 0.5, 14 * sc, 13 * sc, 8 * sc, 11 * sc, pinch=0.14, rot=0.0) * m
    glow = cv2.GaussianBlur(a, (0, 0), 2.2) * m
    out = out * (1 - 0.55 * glow[..., None]) + np.array([170, 255, 248], np.float32) * 0.55 * glow[..., None]
    out = out * (1 - a[..., None]) + np.array([255, 255, 255], np.float32) * a[..., None]

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
crop = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((740, 330, 970, 405))
crop.resize((920, 300), Image.LANCZOS).save(dst.replace(".png", "_eyes.png"))
