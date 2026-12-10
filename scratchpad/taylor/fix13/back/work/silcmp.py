import sys, numpy as np, cv2
from PIL import Image
def bgmask(p):
    a=np.array(Image.open(p).convert('RGB').resize((1664,2496),Image.LANCZOS)).astype(np.float32)
    lum=a.mean(2); sat=a.max(2)-a.min(2)
    cand=((lum>150)&(sat<28)).astype(np.uint8)
    n,lab=cv2.connectedComponents(cand,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    return np.isin(lab,list(border)),a
ref,ra=bgmask(sys.argv[1])
for p in sys.argv[2:]:
    m,a=bgmask(p)
    # overlay: red = only ref figure, green = only gen figure
    o=(ra*0.5+a*0.5).astype(np.uint8)
    o[(~ref)&m]=[255,0,0]; o[ref&(~m)]=[0,200,0]
    print(p, 'ref-only',((~ref)&m).sum(),'gen-only',(ref&(~m)).sum())
    Image.fromarray(o).resize((832,1248)).save(p.split('/')[-1].replace('.png','_sil.png'))
