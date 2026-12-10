import sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from pieces_balls import *
from preview import sheet
canon=np.asarray(Image.open('../../him/him_front_Apose.png').convert('RGB')).astype(float)
out=canon.copy(); ch=np.zeros(canon.shape[:2],bool)
F=np.array([0.872,0.784,0.784])
stud(out,ch,(823.7,472.3),7.0,BLACK,(823.7,472.3),3.0,F)
stud(out,ch,(857.2,469.4),7.0,BLACK,(857.2,469.4),3.0,F)
stud(out,ch,(920.7,312.6),6.8,BLACK,(920.7,312.6),3.2,F)
stud(out,ch,(920.7,326.2),6.8,BLACK,(920.7,326.2),3.2,F)
sheet(canon,out,[(812,458,868,482),(908,302,934,336)],'work/t_vamp.png')
np.save('work/t_out.npy',out.astype(np.float32)[440:500,800:950])
