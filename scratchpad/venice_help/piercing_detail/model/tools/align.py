# Register a model output to its x4 input crop (affine ECC on blurred gray, jewellery excluded), save aligned x4.
import sys, cv2; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
def gray(a): return cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32),(0,0),2.0)
def align(g,tag,excl=None):
    inp=load(f'{W}/in_{g}.png'); H,Wd=inp.shape[:2]
    out=np.asarray(Image.open(f'{W}/{tag}_{g}.png').convert('RGB').resize((Wd,H),Image.LANCZOS)).astype(np.float32)
    m=np.ones((H,Wd),np.uint8)
    if excl is not None: m[excl]=0
    warp=np.eye(2,3,dtype=np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6)
    try:
        cc,warp=cv2.findTransformECC(gray(inp),gray(out),warp,cv2.MOTION_AFFINE,crit,m,5)
    except cv2.error as e:
        print('ECC fail',e); cc=None
    al=cv2.warpAffine(out,warp,(Wd,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return inp,al,warp,cc
if __name__=='__main__':
    tag=sys.argv[1]
    for g in sys.argv[2:]:
        inp,al,warp,cc=align(g,tag)
        d0=np.abs(inp-np.asarray(Image.open(f'{W}/{tag}_{g}.png').convert('RGB').resize(inp.shape[1::-1],Image.LANCZOS)).astype(np.float32)).mean()
        print(g,'cc',cc,'warp',np.round(warp,4).tolist(),'meanabs before',round(d0,2),'after',round(np.abs(inp-al).mean(),2))
