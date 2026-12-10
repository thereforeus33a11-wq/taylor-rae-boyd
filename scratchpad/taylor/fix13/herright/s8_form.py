"""covered skin keeps its form: transfer the shading (luminance ratio) of a model re-shade of the pale areas
onto the pale skin only; exact tan-line edges, outlines and rim light are kept."""
import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
B=load('w/B0b.png'); C=load('w/C0d.png')
Pb=np.load('w/hl_Pb.npy').astype(np.float32)
hand=np.load('w/hand_D.npy')
arm=np.array(Image.open('m/arm.png'))>127
A=np.load('w/hl_garmA.npy').astype(np.float32)
SKB=np.load('w/hl_skin_b.npy').astype(np.float32); SKC=np.load('w/hl_skin_c.npy').astype(np.float32)
L=lum(B)
lines=(L<100).astype(np.uint8)
dl=cv2.distanceTransform(1-lines,cv2.DIST_L2,5)
logr=np.zeros((H,W),np.float32); have=np.zeros((H,W),np.float32)
for f,box in [('w/form_hips.png',(620,940,1010,1330)),('w/form_chest.png',(640,430,1010,800))]:
    x0,y0,x1,y1=box; g=load(f)
    Lg=lum(g); Lr=L[y0:y1,x0:x1]
    pin=cv2.erode((Pb[y0:y1,x0:x1]>0.9).astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    valid=pin&(SKB[y0:y1,x0:x1]>0.5)&~hand[y0:y1,x0:x1]&(dl[y0:y1,x0:x1]>7)&(Lg>100)
    # keep the box edges out (feather the box)
    bw=np.ones((y1-y0,x1-x0),np.float32); bw[:8]=0; bw[-8:]=0; bw[:,:8]=0; bw[:,-8:]=0
    bw=cv2.GaussianBlur(bw,(0,0),6)
    r=np.log(np.clip(Lg,1,255)/np.clip(Lr,1,255))
    v=valid.astype(np.float32)*bw
    num=cv2.GaussianBlur(r*v,(0,0),3.5); den=cv2.GaussianBlur(v,(0,0),3.5)
    r1=num/np.maximum(den,1e-4)
    num2=cv2.GaussianBlur(r*v,(0,0),7); den2=cv2.GaussianBlur(v,(0,0),7)
    r2=num2/np.maximum(den2,1e-4)
    a=np.clip(den/0.5,0,1)
    rr=r1*a+r2*(1-a)
    conf=np.clip(den2/0.25,0,1)
    logr[y0:y1,x0:x1]+=rr*conf*bw; have[y0:y1,x0:x1]=np.maximum(have[y0:y1,x0:x1],conf*bw)
logr=np.clip(logr,np.log(0.80),np.log(1.08))
# only on pale skin, away from outlines (rim light stays), not on the hand or the forearm
gate=np.clip(cv2.GaussianBlur(Pb,(0,0),0.6),0,1)*np.clip((dl-5.0)/10.0,0,1)*(~hand)*(~(arm&(yy>700)))
gate=gate*np.clip((SKB-0.3)/0.4,0,1)
K=np.array([0.62,1.0,1.28],np.float32)   # shadows of pale skin get warmer/peachier (spec 8b)
def apply(img,g):
    return img*np.exp((logr*g)[...,None]*K)
Bn=apply(B,gate)
gc=gate*(A<0.02)*np.clip((SKC-0.3)/0.4,0,1)
Cn=apply(C,gc)
np.save('w/form_logr.npy',(logr*gate).astype(np.float16))
save(Bn,'w/B0c.png'); save(Cn,'w/C0e.png')
for nm,img,box in [('hips',Bn,(620,940,1010,1330)),('chest',Bn,(640,430,1010,800))]:
    x0,y0,x1,y1=box; save(np.concatenate([B[y0:y1,x0:x1],img[y0:y1,x0:x1]],1),'v/form_res_%s.png'%nm)
x0,y0,x1,y1=(620,1080,1010,1330); save(np.concatenate([C[y0:y1,x0:x1],Cn[y0:y1,x0:x1]],1),'v/form_res_clothed.png')
