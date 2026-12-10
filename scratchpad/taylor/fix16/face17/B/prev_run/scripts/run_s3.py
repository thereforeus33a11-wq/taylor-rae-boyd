import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s3_face as S
from f17lib import load_rgb, save_rgb, V14
F17 = S.F17
img = load_rgb(os.path.join(F17, 'B/work/s3a_chin.png'))
lab = np.asarray(Image.open(os.path.join(F17, 'B/maps/s1b_labels.png')))
J = json.load(open(os.path.join(F17, 'B/maps/s1b_lines.json')))
out, fi = S.forehead(img, lab, J)
save_rgb(os.path.join(F17, 'B/work/s3b_forehead.png'), out)
out, ei = S.eye_transplant(out, lab, fi['lock'], os.path.join(F17, 'maps/registration_r1.json'), V14['bare'],
                           os.path.join(F17, 'maps/v14_bare_labels.png'))
np.save(os.path.join(F17, 'B/work/s3_eyemask.npy'), ei['newmask'])
np.save(os.path.join(F17, 'B/work/s3_lockmask.npy'), fi['lock'])
save_rgb(os.path.join(F17, 'B/work/s3b2_eyes.png'), out)
out2, bcov, binfo = S.draw_brows(out, fi['lock'].astype(np.float32))
print('brows', binfo)
np.save(os.path.join(F17, 'B/work/s3_browcov.npy'), bcov)
out3, mn = S.mouth_nose(out2)
save_rgb(os.path.join(F17, 'B/work/s3c_brows.png'), out3)
