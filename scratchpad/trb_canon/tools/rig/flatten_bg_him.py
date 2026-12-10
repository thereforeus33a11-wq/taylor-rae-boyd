"""Flatten the background of HIS body art to the app's GL clear colour (repair step, review 1 must-fix 1).

python3 -I flatten_bg_him.py <rig_him dir>
  reads  body/body.png (his front, display version with the fly closed) and body/masks/figure.png (his silhouette, halo pixels included)
  writes repair/body_flat.png (build_rig_him.py and post_rig_him.py read this one) and repair/work/flatten_report.json

Why: live/js/rig.js clears to gl.clearColor(0.79, 0.79, 0.8) = rgb(201,201,204) and the app's views reach outside the
image, so any other background colour shows as a band with a hard edge (and the edge moves with the head weights).

How:
  * B_old = smooth local estimate of the canon background (normalised Gaussian of background pixels away from the edge)
  * every background pixel 5+ px from the figure becomes exactly rgb(201,201,204) (no mottle, no gradient)
  * in the edge band (up to 4 px outside, 3 px inside the mask) each pixel is shifted by (B_new - B_old) instead,
    weighted by how much background it carries: C' = C + w * (B_new - B_old). Anti-aliased edge pixels and the canon's
    thin pale outline halo keep their look relative to the new background, so no grey rim appears.
  * figure pixels 4+ px inside the mask are untouched (pixel-identical to body.png)
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image

RH = sys.argv[1]
BNEW = np.float32([201, 201, 204])
body = np.asarray(Image.open(f'{RH}/body/body.png').convert('RGB')).astype(np.float32)
fig = np.asarray(Image.open(f'{RH}/body/masks/figure.png')) > 127
bg = ~fig
H, W = fig.shape
# distances: outside -> to the nearest figure pixel; inside -> to the nearest background pixel (1 = edge pixel)
d_out = cv2.distanceTransform(bg.astype(np.uint8), cv2.DIST_L2, 5)
d_in = cv2.distanceTransform(fig.astype(np.uint8), cv2.DIST_L2, 5)
# canon background estimate from clean background pixels (>= 4 px from the figure, so the halo does not leak in)
clean = (bg & (d_out >= 4)).astype(np.float32)
num = cv2.GaussianBlur(body * clean[..., None], (0, 0), 18)
den = cv2.GaussianBlur(clean, (0, 0), 18)
B_old = num / np.maximum(den[..., None], 1e-4)
shift = BNEW - B_old
# weight of the shift: 1 on background and on the outer 2 px of the mask (AA + halo), 0.5 at 3 px, 0 from 4 px inside
w = np.where(bg, 1.0, np.clip(1.0 - (d_in - 2.0) / 2.0, 0.0, 1.0) * (d_in <= 3.5)).astype(np.float32)
out = body + shift * w[..., None]
# far background: exactly the clear colour (ramp from the shifted canon at 2 px to flat at 5 px outside the figure)
k = np.clip((d_out - 2.0) / 3.0, 0.0, 1.0) * bg
out = out * (1 - k[..., None]) + BNEW * k[..., None]
out8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
os.makedirs(f'{RH}/repair/work', exist_ok=True)
Image.fromarray(out8, 'RGB').save(f'{RH}/repair/body_flat.png')

o = out8.astype(np.int16)
b8 = np.round(body).astype(np.int16)
far = bg & (d_out >= 5)
inner = fig & (d_in >= 4)
rep = {
    'clear_colour': [201, 201, 204],
    'canon_bg_mean_top_rows': np.round(body[:40][bg[:40]].mean(0), 1).tolist(),
    'canon_bg_mean_bottom_rows': np.round(body[-40:][bg[-40:]].mean(0), 1).tolist(),
    'far_bg_px': int(far.sum()),
    'far_bg_not_exact_px': int((np.abs(o[far] - BNEW.astype(np.int16)).max(1) > 0).sum()),
    'figure_inner_px': int(inner.sum()),
    'figure_inner_changed_px': int((np.abs(o[inner] - b8[inner]).max(1) > 0).sum()),
    'edge_band_px': int((~far & ~inner).sum()),
    'mean_shift_applied': np.round(shift[bg].mean(0), 1).tolist(),
}
json.dump(rep, open(f'{RH}/repair/work/flatten_report.json', 'w'), indent=1)
print(json.dumps(rep))
