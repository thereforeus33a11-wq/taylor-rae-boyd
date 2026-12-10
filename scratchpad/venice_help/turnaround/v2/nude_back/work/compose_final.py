# Build nude_back FINAL from: r2_p3 (body, upscaled, thigh-gap fold painted out), r2_p4 (feet),
# the clothed v2 back source (head/hair above the choker top, and the background plate).
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
W = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/nude_back/work/'
SRC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_back.png'
out_path = sys.argv[1]
S = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
N3 = np.asarray(Image.open(W + 'r2_p3_gapfix4.png').convert('RGB')).copy()
N4 = N3.copy(); N4[1900:] = np.asarray(Image.open(W + 'feet_r2_p4_up_y1900.png').convert('RGB'))  # r2_p4 upscaled, rows 1900-2495 only (feet)
H, Wd = S.shape[:2]

# 1) soften the crease-top shine and the two round shine spots on the seat (keep ~15% of each)
for (x0, x1, y0, y1) in [(812, 843, 1082, 1135), (716, 758, 1130, 1180), (889, 931, 1133, 1181)]:
    sub = N3[y0:y1, x0:x1].astype(int); L = sub.mean(2); sat = sub.max(2) - sub.min(2)
    m = ((L > 226) & (sat < 60)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    full = np.zeros((H, Wd), np.uint8); full[y0:y1, x0:x1] = m * 255
    inp = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(N3, cv2.COLOR_RGB2BGR), full, 7, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
    inp = cv2.GaussianBlur(inp, (0, 0), 3)
    f = (cv2.GaussianBlur(full.astype(np.float32), (0, 0), 2.5) / 255 * 0.85)[..., None]
    N3 = (inp * f + N3 * (1 - f)).astype(np.uint8)

# 2) foreground masks of each nude render against its own background
def fgmask(a, thr=26):
    a = a.astype(np.int16)
    bg = np.median(np.concatenate([a[:, :80], a[:, -80:]], 1), 1)
    m = np.abs(a - bg[:, None, :]).max(2) > thr
    m = ndi.binary_opening(m, iterations=1)
    lab, n = ndi.label(m); sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 3000])
    return ndi.binary_closing(keep, iterations=2)
M3 = fgmask(N3); M4 = fgmask(N4)

# 3) feet from r2_p4: blend rows 1960-2040 (lower shins), r2_p4 below
y = np.arange(H, dtype=np.float32)[:, None]
w = np.clip((y - 1960) / 80, 0, 1); w = w * w * (3 - 2 * w)
N = N3.astype(np.float32) * (1 - w[..., None]) + N4.astype(np.float32) * w[..., None]
M = (M3 * (1 - w) + M4 * w) > 0.5
M = ndi.binary_fill_holes(M) & ~(ndi.binary_fill_holes(M) & ~M & False)  # keep the open thigh gap as background
Mf = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 0.9)[..., None]

# 4) clean background plate from the source: remove the clothed figure, fill row-wise, add matching grain
Ssub = S.astype(np.int16)
bgS = np.median(np.concatenate([Ssub[:, :80], Ssub[:, -80:]], 1), 1)
MS = np.abs(Ssub - bgS[:, None, :]).max(2) > 22
MS = ndi.binary_dilation(ndi.binary_fill_holes(MS), iterations=8)
plate = S.copy()
xs = np.arange(Wd)
for yy in range(H):
    row = MS[yy]
    if row.any():
        good = ~row
        for c in range(3):
            plate[yy, row, c] = np.interp(xs[row], xs[good], S[yy, good, c])
fillm = MS.astype(np.float32)
sm = cv2.GaussianBlur(plate, (0, 0), 5)
rng = np.random.default_rng(7)
grain = rng.normal(0, 2.0, (H, Wd, 1)).astype(np.float32)
grain = cv2.GaussianBlur(grain, (0, 0), 0.8)[..., None] * 1.6
plate = sm * fillm[..., None] + S * (1 - fillm[..., None]) + grain * fillm[..., None]

# 5) body over the plate
body = N * Mf + plate * (1 - Mf)

# 6) head/hair from the source above the choker top (choker starts y 468): source <=456, nude >=466
cut = np.clip((y - 456) / 10, 0, 1); cut = cut * cut * (3 - 2 * cut)
outimg = S * (1 - cut[..., None]) + body * cut[..., None]

# 7) heels/ankles: r2_p4 painted pink heels (not on the blush map); pull them most of the way back to skin
o = outimg
fy0 = 2240
reg = o[fy0:, 450:1250]
R, G = reg[..., 0], reg[..., 1]
pink = (R - G)
skin_m = (pink > 18) & (pink < 42) & (R > 200)
skin = np.median(reg[skin_m], 0) if skin_m.sum() > 50 else np.array([243, 214, 205], np.float32)
alpha = np.clip((pink - 44) / 40, 0, 1) * 0.7
alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 2)[..., None]
lum = reg.mean(2, keepdims=True); target = skin[None, None, :] * (lum / skin.mean())
o[fy0:, 450:1250] = reg * (1 - alpha) + np.clip(target, 0, 255) * alpha

# 8) thumbnails: shorten the long talon spikes to about 28 px (canon ~27 px), anchored at the nail base
def shorten(o, x0, x1, y0, y1, base_right, factor=0.55):
    box = o[y0:y1, x0:x1].copy(); pl = plate[y0:y1, x0:x1]
    L = box.mean(2)
    m = (L < 110).astype(np.float32)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)); m = cv2.GaussianBlur(m, (0, 0), 0.7)
    # also clear the faint anti-aliased trail of the old tip (anything off the plate beyond the new tip)
    diff = np.abs(box - pl).max(2) > 10
    h0, w0 = m.shape; nw0 = int(round(w0 * factor))
    trail = np.zeros_like(m)
    if base_right: trail[:, :w0 - nw0] = diff[:, :w0 - nw0]
    else: trail[:, nw0:] = diff[:, nw0:]
    m = np.maximum(m, cv2.GaussianBlur(trail.astype(np.float32), (0, 0), 0.6))
    cleared = box * (1 - m[..., None]) + pl * m[..., None]
    h, w = m.shape; nw = max(1, int(round(w * factor)))
    sm = cv2.resize(m, (nw, h), interpolation=cv2.INTER_AREA); sb = cv2.resize(box, (nw, h), interpolation=cv2.INTER_AREA)
    if base_right: xs = slice(w - nw, w)
    else: xs = slice(0, nw)
    cl = cleared.copy(); cl[:, xs] = sb * sm[..., None] + cleared[:, xs] * (1 - sm[..., None])
    o[y0:y1, x0:x1] = cl
# spikes end where the thumb starts: image-left nail base at x~252 (tip points left), image-right base at x~1405
shorten(o, 194, 254, 1144, 1168, base_right=True)
shorten(o, 1403, 1464, 1148, 1172, base_right=False)
outimg = o

Image.fromarray(np.clip(outimg, 0, 255).astype(np.uint8)).save(out_path)
print('saved', out_path, outimg.shape)
