import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def fig(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    g=a.mean(2)
    # outline grey ~170 and skin/cloth; background near-black. Use outline: pixels > 120 grey-ish ring. Use bg = dark & border-connected
    dark=g<40
    lab,_=ndi.label(dark)
    border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(border))
    return ~bg, a
for name,p in [('ref','T_51489_mine.png'),('now','../now_B.png'),('base','../../new_body/detail/mouth/final_E2_MB.png')]:
    m,a=fig(p)
    print(name)
    for y in range(560,1200,20):
        row=m[y]
        lab,n=ndi.label(row)
        segs=[(np.where(lab==i)[0][0],np.where(lab==i)[0][-1]) for i in range(1,n+1)]
        segs=[s for s in segs if s[1]-s[0]>8]
        print(y, segs)
