# s8b: back-of-thigh seam at y~1400 (both images): the rim band's inner edge jogs ~2 px and a faint grey tick
# crosses the rim and the background. The outline there is straight, so rows 1395-1407 are rebuilt by
# interpolating the clean rows just above and below, each shifted along the line's measured slope (sub-pixel),
# which keeps the line's own anti-aliasing.
import sys; sys.path.insert(0,'tools')
from lib14 import *
def centre(img,y,x0=685,x1=712):
    r=255-lum(img)[y,x0:x1]; r=np.where(r>100,r,0); return x0+(r*np.arange(x1-x0)).sum()/max(r.sum(),1)
def fix(img):
    out=img.copy()
    ys=[y for y in range(1378,1428) if not (1393<=y<=1409)]
    cs=[centre(img,y) for y in ys]; s,b=np.polyfit(ys,cs,1)
    print('slope %.3f px/row'%s)
    ya,yb=1393,1409
    xs=np.arange(684,724,dtype=np.float32)
    def rowshift(y,dy):
        return np.stack([np.interp(xs-dy*s,np.arange(img.shape[1]),img[y,:,c]) for c in range(3)],1)
    for y in range(ya+1,yb):
        wa=(yb-y)/(yb-ya); wb=1-wa
        v=wa*rowshift(ya,y-ya)+wb*rowshift(yb,y-yb)
        # feather the right end into the untouched skin
        fe=np.clip((723-xs)/5.0,0,1)[:,None]
        out[y,684:724]=v*fe+img[y,684:724]*(1-fe)
    return out
C=load('w/s8a_C.png'); B=load('w/s8a_B.png')
C2=fix(C); B2=fix(B)
save(C2,'w/s8b_C.png'); save(B2,'w/s8b_B.png')
