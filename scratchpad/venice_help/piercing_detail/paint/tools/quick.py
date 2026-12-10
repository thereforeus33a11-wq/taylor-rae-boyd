import sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from preview import sheet
c=np.asarray(Image.open('../../him/him_front_Apose.png').convert('RGB')).astype(float)
o=np.asarray(Image.open(sys.argv[1] if len(sys.argv)>1 else 'front_detailed.png').convert('RGB')).astype(float)
sheet(c,o,[(816,416,860,450),(812,458,868,482),(908,302,934,336)],'work/q_face.png',Z=8)
sheet(c,o,[(986,348,1012,402),(944,404,976,448),(714,426,752,466),(676,396,708,428)],'work/q_ears.png',Z=7)
sheet(c,o,[(796,958,882,1012)],'work/q_navel.png',Z=7)
