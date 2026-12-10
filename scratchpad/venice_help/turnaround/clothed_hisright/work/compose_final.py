#!/usr/bin/env python3
"""Compose the v3 candidate: guide_v3 (paint-over of FINAL r1_b) + seedream hand crop (v3_hand,
squashed to the foreshortened A-pose length) + seedream head crop ear region (v3_head).
All seedream crop outputs are pixel-aligned with their input crops (checked: shift 0,0)."""
import sys
import numpy as np
from PIL import Image, ImageFilter

D = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/clothed_hisright'
OUT = sys.argv[1] if len(sys.argv) > 1 else D + '/work/v3_composite.png'
SQ = float(sys.argv[2]) if len(sys.argv) > 2 else 0.772

G = np.asarray(Image.open(D + '/work/guide_v3b.png').convert('RGB')).astype(np.float32)   # guide_v3 with the nape-tint fix
H, W = G.shape[:2]


def back(f, box):
    im = Image.open(D + '/' + f).convert('RGB').resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    full = G.copy(); full[box[1]:box[3], box[0]:box[2]] = np.asarray(im).astype(np.float32)
    return full


def soft(m, r):
    return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


# ---- hand and high rip from the v3 hand crop
HB = (640, 960, 1000, 1400)
Hc = back('v3_hand.png', HB)
m = np.zeros((H, W), np.float32); m[1088:1372, 728:950] = 1; m[1004:1088, 728:850] = 1
img = G * (1 - soft(m, 5)[..., None]) + Hc * soft(m, 5)[..., None]

# squash the gloved hand (below the cuff) to the foreshortened length of an arm angled ~30 deg toward the viewer
X0, X1, YS, YE = 736, 876, 1150, 1354
YT = int(round(YS + (YE - YS) * SQ))
seg = img[YS:YE, X0:X1]
sq = np.asarray(Image.fromarray(seg.clip(0, 255).astype(np.uint8)).resize((X1 - X0, YT - YS), Image.LANCZOS)).astype(np.float32)
layer = img.copy()
layer[YS:YT, X0:X1] = sq
layer[YT:YE + 8, X0:X1] = G[YT:YE + 8, X0:X1]                 # jeans + outseam below the new fingertips
for i, y in enumerate(range(YT - 3, YT + 3)):                   # short crossfade at the join
    t = (i + 0.5) / 6
    src_row = sq[-1] if y >= YT else sq[y - YS]
    layer[y, X0:X1] = src_row * (1 - t) + G[y, X0:X1] * t
mm = np.zeros((H, W), np.float32); mm[YS:YE + 8, X0 + 3:X1 - 3] = 1
mm = soft(mm, 2.5); mm[YS:YS + 3] = np.maximum(mm[YS:YS + 3], 0)
img = img * (1 - mm[..., None]) + layer * mm[..., None]

# ---- upper arm and forearm (above the cuff) from the full v2_b cleanup: removes the doubled outlines of the paste
V2B = np.asarray(Image.open(D + '/v2_b.png').convert('RGB')).astype(np.float32)
am = np.zeros((H, W), np.float32); am[752:1014, 702:846] = 1
am = soft(am, 4)
img = img * (1 - am[..., None]) + V2B * am[..., None]

# ---- ear and side hair from the v3 head crop (face, lips and freckles stay from the guide)
HD = (600, 150, 1000, 500)
Hh = back('v3_head.png', HD)
em = np.zeros((H, W), np.float32); em[255:425, 688:818] = 1; em[262:352, 810:846] = 1
em = soft(em, 6)
img = img * (1 - em[..., None]) + Hh * em[..., None]

# faint dark speck above the lobe hoop (the reviewer's 'extra stud') -> ear skin
yy, xx = np.mgrid[0:H, 0:W]
for (cx, cy, r) in ((776.5, 387.5, 4.0),):
    ring = [img[int(cy + rr * np.sin(a)), int(cx + rr * np.cos(a))] for a in np.linspace(0, 2 * np.pi, 40, endpoint=False) for rr in (6, 8)]
    col = np.median(np.array(ring), axis=0)
    k = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)) ** 2)
    img = img * (1 - k[..., None]) + col * k[..., None]
# ---- outseam: replace the jittery toned stripe by one clean, thin, subtle seam line along the original path
from PIL import ImageDraw
F = np.asarray(Image.open(D + '/FINAL.png').convert('RGB')).astype(np.float32); L = F.mean(axis=2)
cx = 790.0; ys_r, cs_r = [], []
for y in range(1395, 2040):
    lo = int(cx) - 12
    prof = np.convolve(L[y, lo:lo + 25], np.ones(5) / 5, 'same'); k = int(np.argmax(prof))
    base = min(np.median(L[y, lo - 14:lo]), np.median(L[y, lo + 25:lo + 39]))
    if prof[k] - base < 25:
        continue
    cx = 0.8 * cx + 0.2 * (lo + k); ys_r.append(y); cs_r.append(lo + k)
ys_r = np.array(ys_r); cs_r = np.array(cs_r, np.float64)
yy_all = np.arange(1312, 2036)
c_all = np.interp(yy_all, ys_r, cs_r)
top = yy_all < 1395
c_all[top] = np.interp(yy_all[top], [1312, 1395], [787.5, c_all[~top][0]])
for win in (41, 21):
    pad = np.pad(c_all, win // 2, mode='edge'); c_all = np.convolve(pad, np.ones(win) / win, 'valid')
clean = img.copy()
for y, c in zip(yy_all, c_all):
    c = int(round(c)); l = np.median(img[y, c - 20:c - 12], axis=0); r = np.median(img[y, c + 13:c + 21], axis=0)
    t = np.linspace(0, 1, 25)[:, None]
    clean[y, c - 12:c + 13] = l * (1 - t) + r * t
band = np.zeros((H, W), np.float32)
for y, c in zip(yy_all, c_all):
    band[y, int(round(c)) - 11:int(round(c)) + 12] = 1
cl_blur = np.stack([np.asarray(Image.fromarray(clean[..., i].clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))) for i in range(3)], -1).astype(np.float32)
bm = soft(band, 1.5)
img = img * (1 - bm[..., None]) + cl_blur * bm[..., None]
ln = Image.new('L', (W * 4, H * 4), 0)
ImageDraw.Draw(ln).line([(c * 4, y * 4) for y, c in zip(yy_all[::3], c_all[::3])], fill=255, width=22, joint='curve')
ln = np.asarray(ln.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
fade = np.clip((np.arange(H) - 1312) / 6.0, 0, 1) * np.clip((2036 - np.arange(H)) / 6.0, 0, 1)
ln *= fade[:, None]
img = img * (1 - ln[..., None]) + np.array([60, 58, 64], np.float32) * ln[..., None]

Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(OUT)
A = img.astype(int); reg = A[1040:1450, 735:870]
skin = (reg[..., 0] > 150) & (reg[..., 0] - reg[..., 2] > 30) & (reg[..., 0] - reg[..., 1] > 25)
ys = np.where(skin.any(1))[0]
print('wrote', OUT, 'fingertip skin row', 1040 + ys.max(), 'hand bottom', YT)
