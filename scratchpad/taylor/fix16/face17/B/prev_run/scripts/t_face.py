import os, sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, 'B/scripts'); sys.path.insert(0, 'tools')
from f17lib import load_rgb, save_rgb, V14, luma
import s3_face as S3, s3b_eyes as E, s3c_brows as BR
img = load_rgb('B/work/s2_result.png')
lab = np.asarray(Image.open('B/maps/s1b_labels.png'))
J = json.load(open('B/maps/s1b_lines.json'))
img, ci = S3.chin(img)
lock = S3.lock_mask(img.shape, J)
img, hole = BR.erase_old(img, lab, J)
save_rgb('B/work/t_erase.png', img)
img, ei = E.transplant3(img, lab, lock, 'maps/registration_r1.json', V14['bare'], 'maps/v14_bare_labels.png')
img, bcov, binfo = BR.draw(img)
img, mn = S3.mouth_nose(img)
save_rgb('B/work/t_face.png', img)
print(binfo)
