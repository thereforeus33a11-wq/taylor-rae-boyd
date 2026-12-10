import numpy as np, cv2
from PIL import Image
FIX='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/'
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/legs/'
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)
def save(a,p): Image.fromarray(np.clip(np.round(a),0,255).astype(np.uint8)).save(p)
BG_K=300  # column offset into clean background (x+300 is clean bg for x in ~800..1140, y>=1268)
def bgtex(img, y0,y1,x0,x1, k=BG_K):
    return img[y0:y1, x0+k:x1+k].copy()
def down(c4, W_, H_):
    """4x float canvas (0..1) -> 1x via LANCZOS, clipped"""
    im=Image.fromarray((c4*255).astype(np.float32), mode='F')
    im=im.resize((W_,H_), Image.LANCZOS)
    return np.clip(np.asarray(im)/255.0,0,1)
def densify(pts, step=0.1):
    pts=np.asarray(pts,float); out=[pts[0]]
    for a,b in zip(pts[:-1],pts[1:]):
        n=max(1,int(np.ceil(np.hypot(*(b-a))/step)))
        for t in np.linspace(0,1,n+1)[1:]: out.append(a+(b-a)*t)
    return np.array(out)
def stroke_cov(pts, widths, box, S=4):
    """pts: list of (x,y) in 1x pixel-centre coords; widths: per-point width (1x px). box=(x0,y0,x1,y1). returns coverage (H,W)"""
    x0,y0,x1,y1=box; Wb=x1-x0; Hb=y1-y0
    c=np.zeros((Hb*S,Wb*S),np.uint8)
    P=np.asarray(pts,float); Wd=np.asarray(widths,float)
    # densify with interpolated widths
    D=[];WW=[]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; n=max(1,int(np.ceil(np.hypot(*(b-a))/0.1)))
        for t in np.linspace(0,1,n+1)[:-1]:
            D.append(a+(b-a)*t); WW.append(Wd[i]+(Wd[i+1]-Wd[i])*t)
    D.append(P[-1]); WW.append(Wd[-1])
    sh=4; F=1<<sh
    for (x,y),w in zip(D,WW):
        cx=((x-x0)*S+(S-1)/2.0); cy=((y-y0)*S+(S-1)/2.0); r=w*S/2.0
        cv2.circle(c,(int(round(cx*F)),int(round(cy*F))),int(round(r*F)),255,-1,cv2.LINE_AA,sh)
    return down(c.astype(np.float64)/255.0, Wb, Hb)
def poly_cov(pts, box, S=4):
    x0,y0,x1,y1=box; Wb=x1-x0; Hb=y1-y0
    c=np.zeros((Hb*S,Wb*S),np.uint8); sh=4; F=1<<sh
    P=np.array([[int(round(((x-x0)*S+(S-1)/2.0)*F)), int(round(((y-y0)*S+(S-1)/2.0)*F))] for x,y in pts],np.int32)
    cv2.fillPoly(c,[P],255,cv2.LINE_AA,sh)
    return down(c.astype(np.float64)/255.0, Wb, Hb)
def hexc(s): s=s.lstrip('#'); return np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
