"""Replace the ahoge: above the head silhouette (head found by opening away thin strands), take the AI crop's
pixels where they are figure, background elsewhere. python ahoge.py base.png aicrop.png X0 Y0 out.png"""
import sys, numpy as np, cv2
from PIL import Image
base = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)
ai = np.array(Image.open(sys.argv[2]).convert("RGB")).astype(np.float32)
X0, Y0 = int(sys.argv[3]), int(sys.argv[4]); out_path = sys.argv[5]
h, w = ai.shape[:2]
inp = base[Y0:Y0 + h, X0:X0 + w]
def bgmask(a):
    bgc = np.median(a[5:40, 5:120].reshape(-1, 3), 0)
    return (np.abs(a - bgc).max(2) < 14) & ((a.max(2) - a.min(2)) < 16)
fig_in = ~bgmask(inp); fig_ai = ~bgmask(ai)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))
head = cv2.morphologyEx(fig_in.astype(np.uint8), cv2.MORPH_OPEN, k).astype(bool)
top = np.where(head.any(0), head.argmax(0), h)
rows = np.arange(h)[:, None]
region = rows < (top[None, :] - 3)
region[220:, :] = False                       # ahoge lives in the top part of the crop only
R_, G_, B_ = inp[..., 0], inp[..., 1], inp[..., 2]
visor = (R_ > 85) & (G_ < 90) & (R_ > G_ + 45)
visor = cv2.dilate(visor.astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
region &= ~visor                              # never touch the visor
bgrow = np.median(inp[:, 5:60], 1)            # per-row background from the crop's far edge
res = inp.copy()
take = region & fig_ai
clear = region & ~fig_ai
res[clear] = np.broadcast_to(bgrow[:, None, :], res.shape)[clear]
res[take] = ai[take]
# soften the paste boundary at the head top by 2 px
edge = cv2.dilate(region.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~region
out = base.copy(); out[Y0:Y0 + h, X0:X0 + w] = res
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_path)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((X0 + 150, Y0, X0 + 650, Y0 + 300)).save(out_path.replace(".png", "_top.png"))
print("region px", int(region.sum()), "taken", int(take.sum()))
