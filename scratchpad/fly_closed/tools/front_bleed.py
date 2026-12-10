"""Front: find where the fly paste's soft edge lets old open-V skin show through the new waistband, and give those
pixels the tool's own drawn value at full weight.
python3 -I front_bleed.py <scratchpad> <workdir>
Runs an unmodified copy of rig_him/tools/body_fly_draft.py (in tools/_copy) on the canon front, checks that it
reproduces rig_him/body/body.png on every fly-mask pixel, then reads the tool's drawn (pre-paste) image."""
import sys, os, json, hashlib
import numpy as np
from PIL import Image
S, WD = sys.argv[1], sys.argv[2]
os.makedirs(WD, exist_ok=True)
CANON = f'{S}/venice_help/turnaround/final/clothed_front.png'
ns = {'__name__': 'fly'}
sys.argv = ['body_fly_draft.py', CANON, WD]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_copy/body_fly_draft.py')).read(), ns)
B = np.asarray(Image.open(f'{S}/rig_him/body/body.png').convert('RGB'))
fmo = np.asarray(Image.open(f'{S}/rig_him/body/work/fly_region.png'))
D = np.asarray(Image.open(f'{WD}/work/fly_draft.png').convert('RGB'))
fmn = np.asarray(Image.open(f'{WD}/work/fly_region.png'))
M = fmo > 0
rep = dict(tool_mask_equal=bool((fmn == fmo).all()), tool_reproduces_body_png_on_mask=bool((D[M] == B[M]).all()),
           tool_mask_md5_equal=hashlib.md5(open(f'{WD}/work/fly_region.png', 'rb').read()).hexdigest() ==
           hashlib.md5(open(f'{S}/rig_him/body/work/fly_region.png', 'rb').read()).hexdigest())
assert rep['tool_reproduces_body_png_on_mask'] and rep['tool_mask_equal']
canon, draft, fm, TOP = ns['canon'], ns['draft'], ns['fm'], ns['TOP']
H, W = fm.shape
yy, xx = np.mgrid[0:H, 0:W]
top = np.interp(xx, TOP[:, 0], TOP[:, 1])
skin = (canon[..., 0] - canon[..., 2] >= 25) & (canon[..., 0] >= 90)   # skin and its red outline
bleed = (fm > 0) & (fm < 1) & skin & (yy >= top + 3)
fixed = B.copy()
d8 = np.clip(draft + 0.5, 0, 255).astype(np.uint8)
fixed[bleed] = d8[bleed]
ys, xs = np.nonzero(bleed)
rep.update(bleed_px=int(bleed.sum()), bleed_box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
           bleed_inside_mask=bool(M[bleed].all()),
           bleed_fm_range=[float(fm[bleed].min()), float(fm[bleed].max())],
           changed_vs_body_png=int((fixed != B).any(2).sum()))
cb = (fixed != B).any(2)
r, g, b = [fixed[..., i].astype(int) for i in range(3)]
btn = np.hypot(xx - 836, yy - 1058) < 15
warm_after = (r - b >= 14) & (r >= 60) & M & ~btn & (yy >= top + 3)
warm_before = (B[..., 0].astype(int) - B[..., 2] >= 14) & (B[..., 0] >= 60) & M & ~btn & (yy >= top + 3)
rep.update(warm_below_band_top_before=int(warm_before.sum()), warm_below_band_top_after=int(warm_after.sum()))
np.save(f'{WD}/bleed_mask.npy', bleed)
Image.fromarray(fixed).save(f'{WD}/body_fixed.png')
print(json.dumps(rep, indent=1))
