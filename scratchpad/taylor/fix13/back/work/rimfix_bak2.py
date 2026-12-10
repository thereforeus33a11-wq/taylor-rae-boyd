"""Recolour the neutral-grey rim band that sits just inside the skin outline to the blue-grey rim light
used in the front v13 (spec: blue-grey band inside every skin silhouette, light cyan edges).
Returns a delta field so AA pixels at both band edges are recoloured in proportion to their band share."""
from common import *

FILL_D=np.array([173,182,196],np.float32)   # band on shadow-side skin (measured on front v13)
FILL_L=np.array([200,209,219],np.float32)   # band on lit skin (spec #CBD5DD)
E_INK=np.array([207,229,242],np.float32)    # thin light line next to the outline
E_SKIN=np.array([203,216,228],np.float32)   # thin light line next to the skin

def nblur(v,m,s):
    m=m.astype(np.float32)
    if v.ndim==3:
        num=cv2.GaussianBlur(v*m[...,None],(0,0),s); den=cv2.GaussianBlur(m,(0,0),s)[...,None]
    else:
        num=cv2.GaussianBlur(v*m,(0,0),s); den=cv2.GaussianBlur(m,(0,0),s)
    return num/np.maximum(den,1e-4)

def skin_core(img,band):
    R,G,B=img[...,0],img[...,1],img[...,2]; rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3); l=img.mean(2)
    sk=(rb>45)&(ratio>0.5)&(l>70)
    # skin pixels that have skin on both sides along some axis are real skin, not a speck
    k=np.ones((5,5),np.uint8)
    return cv2.erode(sk.astype(np.uint8),np.ones((3,3),np.uint8))>0

def rim_delta(img,excl,dbg=False):
    R,G,B=img[...,0],img[...,1],img[...,2]
    l=img.mean(2); ch=img.max(2)-img.min(2); rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3)
    bg=bgmask2(img)
    ink=l<100
    outer=ink&(cv2.dilate(bg.astype(np.uint8),np.ones((5,5),np.uint8))>0)
    d_out=cv2.distanceTransform((~outer).astype(np.uint8),cv2.DIST_L2,5)
    bglike=(l>197)&(ch<9)
    cand=~bg&~ink&(ch<36)&(rb<28)&(l>125)&(l<230)&(d_out<=14)&~excl&~bglike
    skin=(rb>45)&(ratio>0.5)&(l>70)&~bg
    n,lab=cv2.connectedComponents(cand.astype(np.uint8),connectivity=8)
    touch=np.zeros(n,bool)
    near_skin=cv2.dilate(skin.astype(np.uint8),np.ones((5,5),np.uint8))>0
    near_ink=cv2.dilate(ink.astype(np.uint8),np.ones((5,5),np.uint8))>0
    t1=np.zeros(n,bool); t1[np.unique(lab[cand&near_skin])]=True
    t2=np.zeros(n,bool); t2[np.unique(lab[cand&near_ink])]=True
    sizes=np.bincount(lab.ravel(),minlength=n)
    keep=t1&t2&(sizes>=12); keep[0]=False
    band=keep[lab]
    # specks inside the band (warm dots, light AA blips) become band too
    bc=cv2.morphologyEx(band.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0
    bc=cv2.morphologyEx(bc.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0
    hole=bc&~band&(l>110)&~bg&~excl&~skin_core(img,band)
    band=band|hole
    # pinkish AA pixels squeezed between a thin band and the outline belong to the band too
    d_in0=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,3)
    for _ in range(2):
        ext=~band&(d_in0<=2.6)&(rb<58)&(l>105)&(l<215)&(cv2.dilate(band.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~bg&~excl
        band=band|ext
    # local means
    Bm=nblur(img,band,5.0)
    Sk=nblur(img,skin&(cv2.dilate(band.astype(np.uint8),np.ones((9,9),np.uint8))>0),4.0)
    Sl=Sk.mean(2); Srb=Sk[...,0]-Sk[...,2]
    zone=(cv2.dilate(band.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~bg&~excl
    Bl=Bm.mean(2); Brb=Bm[...,0]-Bm[...,2]
    w=np.zeros((H,W),np.float32)
    w[band]=1
    ring=zone&~band
    inkside=ring&(l<Bl-12)&(rb<Brb+18)
    w_ink=np.clip((l-15)/np.maximum(Bl-15,1),0,1)
    w_sk=np.clip((Srb-rb)/np.maximum(Srb-Brb,1),0,1)
    w[inkside]=w_ink[inkside]
    sk_r=ring&~inkside
    w[sk_r]=w_sk[sk_r]
    d_in=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,3)
    d_sk=cv2.distanceTransform((~(skin&~zone)).astype(np.uint8),cv2.DIST_L2,3)
    lit=np.clip((Sl-150)/45,0,1)[...,None]
    FILL=FILL_D*(1-lit)+FILL_L*lit
    T=FILL+(E_INK-FILL)*np.clip(2.1-d_in,0,1)[...,None]+(E_SKIN-FILL)*np.clip(1.9-d_sk,0,1)[...,None]
    D=(T-Bm)*w[...,None]
    D[~zone]=0
    if dbg: return D,band,w
    return D

def rim_zone(img,excl):
    D,band,w=rim_delta(img,excl,dbg=True)
    return D,(cv2.dilate(band.astype(np.uint8),np.ones((3,3),np.uint8))>0)

def along_edge_smooth(img,zone,half=3):
    """Average each zone pixel with its neighbours along the local outline direction (tangent of the
    distance-to-ink field): removes speckle and stair-step alternation in thin rim bands, keeps the profile across."""
    l=img.mean(2); ink=(l<100).astype(np.uint8)
    d=cv2.distanceTransform(1-ink,cv2.DIST_L2,5)
    ds=cv2.GaussianBlur(d,(0,0),1.5)
    gx=cv2.Sobel(ds,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(ds,cv2.CV_32F,0,1,ksize=3)
    n=np.sqrt(gx*gx+gy*gy)+1e-6; tx=-gy/n; ty=gx/n
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    acc=np.zeros_like(img); wsum=0
    for t in range(-half,half+1):
        w=np.exp(-0.5*(t/(half*0.7))**2)
        acc+=w*cv2.remap(img,xx+tx*t,yy+ty*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); wsum+=w
    sm_=acc/wsum
    z=cv2.GaussianBlur(zone.astype(np.float32),(0,0),0.5)*zone
    return img*(1-z[...,None])+sm_*z[...,None]
