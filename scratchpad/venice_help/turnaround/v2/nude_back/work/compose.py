# Build nude_back FINAL from: r2_p3 (body, upscaled, thigh-gap fold painted out), r2_p4 (feet),
# the clothed v2 back source (head/hair above the choker top, and the background plate).
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
W = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/nude_back/work/'
SRC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_back.png'
out_path = sys.argv[1]
S = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
N3 = np.asarray(Image.open(W + 'r2_p3_gapfix3.png').convert('RGB')).copy()
N4 = np.asarray(Image.open(W + 'r2_p4_up.png').convert('RGB')).copy()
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

# 3) feet from r2_p4: blend rows 2060-2110 (lower shins), r2_p4 below
y = np.arange(H, dtype=np.float32)[:, None]
w = np.clip((y - 2060) / 50, 0, 1); w = w * w * (3 - 2 * w)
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

# 6) head/hair from the source above the choker top (y 470), soft 8 px seam
cut = np.clip((y - 466) / 8, 0, 1); cut = cut * cut * (3 - 2 * cut)
outimg = S * (1 - cut[..., None]) + body * cut[..., None]
Image.fromarray(np.clip(outimg, 0, 255).astype(np.uint8)).save(out_path)
print('saved', out_path, outimg.shape)
