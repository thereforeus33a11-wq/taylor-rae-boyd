"""Register each generated crop back onto the front v14 frame (crop box 520,424-1080,797).
ECC affine on luma, fitted on pixels OUTSIDE the chest mask (dilated), at 2x the crop size.
Writes gen/reg/<name>.png (crop at 1x, resampled with area filter from a 4x warp) and
gen/reg/report.json (warp, residual outside the mask, geometry checks)."""
import glob, json, os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from geomC import *

BOX = (520, 424, 1080, 797)
bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
M = allowed()
Mc = M[BOX[1]:BOX[3], BOX[0]:BOX[2]]
os.makedirs(os.path.join(HERE, 'gen', 'reg'), exist_ok=True)
rep = {}
files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, 'gen', 'out', '*.png')))
for f in files:
    name = os.path.basename(f)[:-4]
    kind = 'bare' if name.startswith('bare') else 'clothed'
    guide = load(os.path.join(HERE, 'work', 'base_%s.png' % kind))[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    g = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    S = 2
    tgt = cv2.resize(guide.astype(np.float32), (bw * S, bh * S), interpolation=cv2.INTER_CUBIC)
    src = cv2.resize(g, (bw * S, bh * S), interpolation=cv2.INTER_AREA)
    lt = cv2.cvtColor(tgt, cv2.COLOR_RGB2GRAY); ls = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
    keep = ~ndi.binary_dilation(Mc, iterations=6)
    keepS = cv2.resize(keep.astype(np.uint8), (bw * S, bh * S), interpolation=cv2.INTER_NEAREST)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        cc, warp = cv2.findTransformECC(lt, ls, warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), keepS, 5)
    except cv2.error as e:
        print(name, 'ECC failed', e); cc = None
    # warp at 4x then area-downsample to 1x
    S4 = 4
    g4 = cv2.resize(g, (bw * S4, bh * S4), interpolation=cv2.INTER_AREA if g.shape[1] > bw * S4 else cv2.INTER_CUBIC)
    W4 = warp.copy(); W4[:, 2] *= S4 / S
    reg4 = cv2.warpAffine(g4, W4, (bw * S4, bh * S4), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    reg = cv2.resize(reg4, (bw, bh), interpolation=cv2.INTER_AREA)
    reg = np.clip(reg, 0, 255)
    save(reg, os.path.join(HERE, 'gen', 'reg', name + '.png'))
    np.save(os.path.join(HERE, 'gen', 'reg', name + '_4x.npy'), np.clip(reg4, 0, 255).astype(np.uint8))
    res_out = float(np.abs(reg - guide)[keep].mean())
    res_in = float(np.abs(reg - guide)[Mc].mean())
    rep[name] = dict(ecc=None if cc is None else float(cc), warp=warp.tolist(), mad_outside=res_out, mad_inside=res_in)
    print(name, 'ecc %.4f' % (cc or 0), 'mad out %.1f in %.1f' % (res_out, res_in), np.round(warp, 4).tolist())
old = {}
rp = os.path.join(HERE, 'gen', 'reg', 'report.json')
if os.path.exists(rp):
    old = json.load(open(rp))
old.update(rep)
json.dump(old, open(rp, 'w'), indent=1)
