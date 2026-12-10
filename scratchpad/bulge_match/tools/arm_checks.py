"""arm_checks.py HISLEFT HISRIGHT_IN HISRIGHT_OUT FRONT BACK PROOF_MASKS_NPZ OUTDIR

Writes OUTDIR/arm_*.png check images (his-right original orientation unless noted):
  arm_before_after.png   his-right before | after | his-left mirrored (same frame), full arm
  arm_junction.png       seam and elbow, 4x
  arm_waist.png          waist gap and front line, 4x
  arm_band.png           waistband and back tab, 3x
  arm_hand.png           glove, hand and nails, 2x
  arm_hip_z4.png         hip and the dark band below the old fingertips, 3x
  arm_mask_diff.png      after, with M_B outline (cyan) and changed px (magenta)
  arm_overview.png       front | back | his-left | his-right after, 1/4 size
"""
import sys
import numpy as np
import scipy.ndimage as ndi
from PIL import Image

hl, hr0, hr1, fr, bk, mk, out = sys.argv[1:8]
L = Image.open(hl).convert('RGB')
A0 = Image.open(hr0).convert('RGB')
A1 = Image.open(hr1).convert('RGB')
Lm = L.transpose(Image.FLIP_LEFT_RIGHT)


def row(path, box, s, ims):
    cs = []
    for im in ims:
        c = im.crop(box)
        cs.append(c.resize((int(c.width * s), int(c.height * s)), Image.NEAREST if s >= 1 else Image.LANCZOS))
    W = sum(c.width for c in cs) + 8 * (len(cs) - 1)
    o = Image.new('RGB', (W, cs[0].height), (255, 255, 255))
    x = 0
    for c in cs:
        o.paste(c, (x, 0))
        x += c.width + 8
    o.save(path)


row(out + '/arm_before_after.png', (640, 780, 960, 1490), 1, [A0, A1, Lm])
row(out + '/arm_junction.png', (690, 800, 830, 920), 4, [A0, A1, Lm])
row(out + '/arm_waist.png', (770, 900, 850, 1050), 4, [A0, A1])
row(out + '/arm_band.png', (760, 1010, 900, 1100), 3, [A0, A1])
row(out + '/arm_hand.png', (690, 1200, 900, 1480), 2, [A0, A1, Lm])
row(out + '/arm_hip_z4.png', (770, 1090, 900, 1360), 3, [A0, A1])

m = np.load(mk)
MB = m['M_B_mirrored'][:, ::-1]
CH = m['changed_mirrored'][:, ::-1]
a = np.asarray(A1).copy()
edge = MB & ~ndi.binary_erosion(MB)
a[CH] = (0.55 * a[CH] + 0.45 * np.array([255, 0, 200])).astype(np.uint8)
a[ndi.binary_dilation(edge)] = (0, 230, 255)
Image.fromarray(a).crop((600, 760, 980, 1520)).save(out + '/arm_mask_diff.png')

ims = [Image.open(p).convert('RGB') for p in (fr, bk, hl, hr1)]
row(out + '/arm_overview.png', (0, 0, ims[0].width, ims[0].height), 0.25, ims)
