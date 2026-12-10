"""master step 29: restore the hand outline weight (the HR v14a hand pasted in m1 carried thinner lines).
Subpixel growth of the existing ink shape, only where the local line is thinner than the body weight."""
from common import *
from scipy.ndimage import maximum_filter
S4=4
def grow_ink(img, region, target_half=1.9, gmax=0.75, minarea=30, gap=2.1, dbg=None):
    L=lum(img).astype(np.float32)
    im=img.astype(np.float32); chroma=im.max(-1)-im.min(-1)
    core=(L<70)&(chroma<38)&region
    n,lab,st,_=cv2.connectedComponentsWithStats(core.astype(np.uint8),connectivity=8)
    keep=np.zeros_like(core)
    for i in range(1,n):
        if st[i,4]>=minarea: keep|=lab==i
    # ink alpha relative to the local non-ink colour
    inkish=dil(L<150,1)&dil(keep,3)
    valid=dil(keep,6)&~inkish
    S=harmonic_fill(img.astype(np.float32),inkish,valid,iters=500)
    Ls=lum(S).astype(np.float32)
    a=np.clip((Ls-L)/np.maximum(Ls-14,1),0,1)
    a[~dil(keep,3)]=0
    ys,xs=np.nonzero(dil(keep,6)); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    A=a[y0:y1,x0:x1]
    up=cv2.resize(A,None,fx=S4,fy=S4,interpolation=cv2.INTER_LINEAR)
    B=up>=0.5
    dt_in=cv2.distanceTransform(B.astype(np.uint8),cv2.DIST_L2,5)
    half=maximum_filter(dt_in,size=2*S4+1)/S4          # local half width (orig px)
    dout,labs=cv2.distanceTransformWithLabels((~B).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    # map label -> half width of that nearest B pixel
    by,bx=np.nonzero(B)
    lut=np.zeros(labs.max()+1,np.float32)
    lut[labs[by,bx]]=half[by,bx]
    hn=lut[labs]
    g=np.clip(target_half-hn,0,gmax)
    # crisp subpixel growth of the stroke shape (area-averaged back down = 1px AA like the original lines)
    B2=B|(dout<=g*S4)
    # never fill a narrow gap between two strokes (finger-gap slivers, V junctions)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(gap*S4)+1,)*2)
    hi=(up>=0.7)
    gapm=(cv2.morphologyEx(hi.astype(np.uint8),cv2.MORPH_CLOSE,k)>0)&~hi
    gapm=cv2.dilate(gapm.astype(np.uint8),np.ones((3,3),np.uint8))>0
    B2&=~(gapm&~B)
    D=B2.astype(np.float32)
    D[gapm]=up[gapm]
    a2=cv2.resize(D.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    a2=np.maximum(A,a2)
    an=a.copy(); an[y0:y1,x0:x1]=a2
    an[~region]=a[~region]
    out=img.astype(np.float32).copy()
    ch=an>a+0.02
    new=S*(1-an[...,None])+INK*an[...,None]
    out[ch]=new[ch]
    return np.clip(out,0,255)
if __name__=='__main__':
    b=load('w/m28_b.png'); c=load('w/m26_c.png')
    # bare: thumb + fingers + hand back below the wrist
    rb=box(826,1166,962,1306)
    # clothed: exposed fingers/thumb below the glove
    rc=box(826,1196,962,1306)
    save(grow_ink(b,rb),'w/m29_b.png')
    save(grow_ink(c,rc),'w/m29_c.png')
