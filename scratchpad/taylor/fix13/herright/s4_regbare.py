import sys, glob, os; sys.path.insert(0,'tools')
from lib import *
from reg import ecc
C=load('w/C0c.png')
garm=np.zeros((H,W),bool)
for k in ['visor','shirt','shorts','glove','ff','shorts_full']: garm|=mask(k)>0.1
garm=cv2.dilate(garm.astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)
m=(~garm).astype(np.uint8); m[:, :500]=0; m[:,1150:]=0
small=lambda a: cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA)
for f in sorted(glob.glob('gen/bare/full__*.png')):
    g=np.array(Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
    try:
        o,M,cc=ecc(small(C),small(g),'affine',mask=small(m.astype(np.float32))>0.5)
    except Exception as e:
        print(f,'fail',e); continue
    M2=M.copy(); M2[:,2]*=2
    out=cv2.warpAffine(g,M2,(W,H),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    nm=os.path.basename(f)[:-4]
    save(out,'al/'+nm+'.png'); np.save('al/'+nm+'_M.npy',M2)
    print(nm,'cc',round(cc,4),'M',np.round(M2,4).tolist())
