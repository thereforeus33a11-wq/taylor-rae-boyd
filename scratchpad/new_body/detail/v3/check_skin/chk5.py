import numpy as np, cv2
from PIL import Image
from skimage.color import rgb2lab
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
C=np.array(Image.open(B+'detail/v3/cand_A3.png').convert('RGB')).astype(np.float32)
L=rgb2lab(C/255.)
bl=cv2.GaussianBlur(L,(0,0),3)
d=bl[...,0]-L[...,0]
for nm,(x0,y0,x1,y1) in {'hipL':(790,1095,845,1175),'hipR':(1050,1095,1100,1175)}.items():
    sub=d[y0:y1,x0:x1]; m=sub>3
    ys,xs=np.nonzero(m)
    print(nm,'line px',m.sum(),'bbox x',x0+xs.min(),x0+xs.max(),'y',y0+ys.min(),y0+ys.max())
    lab=L[y0:y1,x0:x1][m]; bb=bl[y0:y1,x0:x1][m]
    print('  line Lab mean',np.round(lab.mean(0),1),' surround',np.round(bb.mean(0),1),' max dL',np.round(sub.max(),1))
    print('  chroma line',np.round(np.hypot(lab[:,1],lab[:,2]).mean(),1),'surround',np.round(np.hypot(bb[:,1],bb[:,2]).mean(),1))
    for y in range(y0,y1,8):
        r=sub[y-y0]; xs2=np.nonzero(r>3)[0]
        print('   y',y,'x',(x0+xs2).tolist())
