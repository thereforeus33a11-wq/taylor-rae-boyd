import json
import numpy as np, cv2
from PIL import Image, ImageDraw
T='/home/user/kyoko-agent/taylor'
INK=np.array([16,8,6.]); K=np.array([33/40,36/46,36/48]); C=np.array([210,168,136.])-K*np.array([188,116,90.])
load=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
lum=lambda x: .3*x[...,0]+.59*x[...,1]+.11*x[...,2]
def box(H,W,x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
def cov_poly(H,W,pts,SS=4):
    im=Image.new('L',(W*SS,H*SS),0); ImageDraw.Draw(im).polygon([(x*SS,y*SS) for x,y in pts],fill=255)
    return np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)/255
def cov_line(H,W,pts,w,SS=4):
    im=Image.new('L',(W*SS,H*SS),0); ImageDraw.Draw(im).line([((x+.5)*SS,(y+.5)*SS) for x,y in pts],fill=255,width=int(round(w*SS)))
    return np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)/255

# ---------------- back ----------------
a=load('B0o.png'); v=load(T+'/back_v7.png'); H,W=a.shape[:2]
# rim seam on the right outer thigh: put the v7 pink rim back where v7 has it
m=box(H,W,1035,1215,1078,1436)&(v[...,1]/np.maximum(v[...,0],1)>0.76)&(v[...,0]-v[...,2]>40)&(np.abs(a-v).sum(-1)>10)
a[m]=v[m]; print('back rim',int(m.sum()))
# near-white specks in the right crescent
m=box(H,W,1050,1078,1068,1100)&(a.sum(-1)>680)&(a[...,0]-a[...,2]>15)
a[m]=[240,197,167]; print('back specks',int(m.sum()))
# tan fleck in the hair by the left torso outline
m=box(H,W,664,636,678,660)&(np.abs(a-v).sum(-1)>10)
a[m]=v[m]; print('back fleck',int(m.sum()))
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('B0p.png')

# ---------------- her left ----------------
a=load('HLq.png'); H,W=a.shape[:2]
R,G,B=a[...,0],a[...,1],a[...,2]; Y=lum(a)
m=box(H,W,786,1104,807,1114)&(R-B>50)&(G/np.maximum(R,1)<0.75)&(Y>110)
a[m]=np.clip(a[m]*K+C,0,255); print('hl chip',int(m.sum()))
P=np.array([210,168,136.]); YP=lum(P)
m=box(H,W,900,966,922,987)&(R-B<45)&(Y>60)
al=np.clip((YP-Y)/(YP-12),0,1)
new=INK*al[...,None]+P*(1-al[...,None])
a[m]=new[m]; print('hl streak',int(m.sum()))
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('HLr.png')

# ---------------- her right ----------------
a=load('HRl.png'); v=load(T+'/herright_v7.png'); H,W=a.shape[:2]
# crease stroke above the waist band from v7
m=box(H,W,926,990,949,1028)&(np.abs(a-v).sum(-1)>10)&(v[...,0]-v[...,2]>40)
a[m]=v[m]; print('hr crease',int(m.sum()))
# band: lit/shade split along the crease direction, crease line continued to the waistband
R,G,B=a[...,0],a[...,1],a[...,2]; Y=lum(a)
p0=np.array([940.6,1026.]); p1=np.array([946.6,1052.])
d=(p1-p0)/np.hypot(*(p1-p0)); far=400
nrm=np.array([d[1],-d[0]]); nrm=nrm if nrm[0]>0 else -nrm
q0=p0-d*far+.5; q1=p1+d*far+.5
cl=cov_poly(H,W,[tuple(q0),tuple(q1),tuple(q1+nrm*far),tuple(q0+nrm*far)])
pale=box(H,W,926,1024,956,1058)&(R-B>40)&(G/np.maximum(R,1)>0.76)&(Y>150)
LIT=np.array([238,203,174.]); SH=np.array([210,168,136.])
col=LIT*(1-cl[...,None])+SH*cl[...,None]
a[pale]=col[pale]; print('hr split',int(pale.sum()))
lc=cov_line(H,W,[(940.6,1026),(943.5,1039),(946.4,1051)],1.5)
lc*=pale|box(H,W,938,1024,950,1054)&(a[...,0]-a[...,2]>40)
LINE=np.array([120,66,50.])
a=a*(1-lc[...,None]*0.9)+LINE*(lc[...,None]*0.9)
# arm outline leak: v7 ink back
m=box(H,W,865,1000,877,1036)&(lum(v)<120)&(np.abs(a-v).sum(-1)>10)
a[m]=v[m]; print('hr leak',int(m.sum()))
# near-leg band: highlight pixels inside the band mapped to pale cream
cfg=json.load(open('cfg_bend_hr.json'))['ends'][0]
tp=[(x+.5,y+.5) for x,y in cfg['top']]; bp=[(x+.5,y+.5) for x,y in cfg['bottom']]
cb=np.clip(cov_poly(H,W,tp+[(tp[-1][0],H),(tp[0][0],H)])-cov_poly(H,W,bp+[(bp[-1][0],H),(bp[0][0],H)]),0,1)
R,G,B=a[...,0],a[...,1],a[...,2]
hi=box(H,W,934,1212,946,1250)&(R-B>40)&(R>238)&(B>170)&(cb>0)
mp=np.clip(a*K+C,0,255)
a[hi]=(a*(1-cb[...,None])+mp*cb[...,None])[hi]; print('hr highlight in band',int(hi.sum()))
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('HRm.png')

# ---------------- front ----------------
a=load('F8f.png'); v6=load(T+'/front_v6.png'); H,W=a.shape[:2]
d=np.abs(a-v6).sum(-1)
print('front underbust-rim diff vs v6 px', int((d[645:656,690:708]>10).sum()))
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('F8g.png')
