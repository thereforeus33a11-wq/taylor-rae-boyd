import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, 'B/scripts'); sys.path.insert(0, 'tools')
from f17lib import load_rgb, save_rgb, V14, luma
import s3_face as S3, s3b_eyes as E
import cv2
img = load_rgb('B/work/s2_result.png')
lab = np.asarray(Image.open('B/maps/s1b_labels.png'))
H, W = img.shape[:2]
A = np.array(json.load(open('maps/registration_r1.json'))['features']['eye_R']['ecc']['A'], float)
v14 = load_rgb(V14['bare']); l14 = np.asarray(Image.open('maps/v14_bare_labels.png'))
warped, wlab, inb = E.warp_v14_eye(v14, l14, A, H, W)
F = E.eye_features(warped, wlab, inb)
box = (800, 235, 915, 300)
def cr(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).crop(box).resize(((box[2]-box[0])*5,(box[3]-box[1])*5), Image.NEAREST)
pal = np.array([[200,200,200],[150,150,150],[230,200,150],[220,170,140],[255,0,0],[255,255,255],[0,200,200],[0,0,0],[80,40,0],[255,0,255],[0,255,0],[40,40,40],[120,80,60],[150,220,255],[255,128,0]])
a = cr(warped); b = cr(pal[np.minimum(wlab, 14)]); c = cr(np.where(F[...,None], 255, 0)*np.ones(3))
d = cr(img)
Wd = Image.new('RGB', (a.width*2+10, a.height*2+10), 'white')
for k, im in enumerate((a, b, c, d)): Wd.paste(im, ((k%2)*(a.width+10), (k//2)*(a.height+10)))
Wd.save('B/look/teyes_dbg.png')
