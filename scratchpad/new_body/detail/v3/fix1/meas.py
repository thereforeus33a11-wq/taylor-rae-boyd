import numpy as np, cv2, sys
from PIL import Image
from skimage.color import rgb2lab
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
ims={'r0':B+'v3/fix1/cand_A3_r0.png','new':B+'v3/cand_A3.png'}
boxes={'hipL':(800,1100,836,1165),'hipR':(1055,1100,1092,1165),'crookL':(576,934,600,972),'crookR':(1318,945,1340,995),
 'neck1':(900,532,921,555),'neck2':(921,557,939,575),'neck3':(982,533,1001,558),'neck4':(960,556,983,577)}
for k,p in ims.items():
    C=np.array(Image.open(p).convert('RGB')).astype(np.float32); L=rgb2lab(C/255.)[...,0]
    print(k)
    for nm,(x0,y0,x1,y1) in boxes.items():
        sub=C[y0:y1,x0:x1]; Ls=L[y0:y1,x0:x1]
        bl=cv2.medianBlur(np.clip(L*2.55,0,255).astype(np.uint8),9)[y0:y1,x0:x1]/2.55
        d=bl-Ls; m=(d>2.0)&(Ls>55)
        if m.sum()==0: print(' ',nm,'none'); continue
        core=sub[m]; i=np.argmax(d[m])
        print(f'  {nm}: px {m.sum():3d} maxdL {d[m].max():.1f} meandL {d[m].mean():.1f} deepest {core[i].astype(int)} R-B core mean {np.mean(core[:,0]-core[:,2]):.0f}')
