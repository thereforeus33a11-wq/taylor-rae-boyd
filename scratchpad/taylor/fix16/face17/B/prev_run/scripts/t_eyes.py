import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, 'B/scripts'); sys.path.insert(0, 'tools')
from f17lib import load_rgb, save_rgb, V14, luma
import s3_face as S3, s3b_eyes as E
img = load_rgb('B/work/s2_result.png')
lab = np.asarray(Image.open('B/maps/s1b_labels.png'))
J = json.load(open('B/maps/s1b_lines.json'))
img, ci = S3.chin(img)
kind = sys.argv[1]
H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
if kind == 'clothed':
    img, fi = S3.forehead(img, lab, J); lock = fi['lock']
else:
    lock = S3.lock_mask(img.shape, J)
    ob = ndi.binary_dilation(np.isin(lab, [8]) & (yy > 215) & (yy < 250), iterations=2) & ~lock
    img = S3.fill_split(img, lab, ob, yy)
img, ei = E.transplant3(img, lab, lock, 'maps/registration_r1.json', V14['bare'], 'maps/v14_bare_labels.png')
img, bcov, binfo = S3.draw_brows(img, lock.astype(np.float32))
img, mn = S3.mouth_nose(img)
save_rgb('B/work/t_eyes_%s.png' % kind, img)
print({k:v for k,v in ei.items() if k.startswith("gain")})
