import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W]
C1=load('w/C1a.png'); Gm=load('w/Gw.png')
full=np.array(Image.open('m/shorts_full.png'))>127
shirt=mask('shirt'); glove=mask('glove'); visor=mask('visor'); ff=mask('ff'); shorts=mask('shorts')
band={k:np.array(Image.open('m/band_'+k+'.png'))>127 for k in ['waist','leg','sleeve','under']}
bands=band['waist']|band['leg']|band['sleeve']|band['under']
def dil(m,r): return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))).astype(bool)
ybot=np.full(W,-1)
for x in np.nonzero(full.any(0))[0]: ybot[x]=np.nonzero(full[:,x])[0].max()
# ---- clothed skin layer ----
Rhip=(yy>=np.where(ybot>0,ybot,10**6)[None,:]-4)&(xx>=655)&(xx<=1035)&(yy<=1318)
Rhip|=(glove>0.3)
Rhip&=(yy>1000)
wh=feather(Rhip,1.0)*np.clip((1318-yy)/22.0,0,1)
# fingertips hang below 1318: take the whole hand from the base too (no ghost of the old cut-out fringe)
Rf=(xx>=828)&(xx<=945)&(yy>=1280)&(yy<=1346)
wf=feather(Rf,1.5)*np.clip((1346-yy)/14.0,0,1)
wh=np.maximum(wh,wf)
arm=np.array(Image.open('m/arm.png'))>127
armL=arm&(yy>700)
Rb=dil(bands,6)&~dil(full,0)&~armL
wb=feather(Rb,1.5)
wc=np.maximum(wh,wb)
Kc=blend(C1,Gm,wc)
save(Kc,'w/Kc_tan.png')
# ---- bare skin layer ----
garm=(shirt>0.3)|full|(glove>0.3)|(visor>0.3)|(ff>0.3)|(shorts>0.3)
Rg=dil(garm,4)
# visor cast shadow below the visor
vs=dil(visor>0.3,34)&(yy>150)
Rg|=vs
wg=feather(Rg,2.0)
# feet: the bare takes both feet whole from the base (one consistent drawing; no flip-flop seams)
wfeet=np.clip((yy-2196)/22.0,0,1)*((xx>=590)&(xx<=1010))
Kb=blend(Kc,Gm,np.maximum(np.maximum(wg,wc),wfeet))
save(Kb,'w/Kb_tan.png')
# skinness of tan layers (pre-map), saved for later steps
np.save('w/skin_c.npy',skinness(Kc).astype(np.float16)); np.save('w/skin_b.npy',skinness(Kb).astype(np.float16))
# ---- pale masks ----
def soft(m,s=0.7): return np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),s),0,1)
arm=np.array(Image.open('m/arm.png'))>127
armL=arm&(yy>700)
Pc=soft(bands&~armL)
glovehand=(glove>0.5)
# bare: the shirt torso pale stops at the BARE image's own arm front outline (the base arm sits 2-4 px left of the clothed one)
ptsb=line_center(Kb,575,712,824,858,thr=90); cob=np.polyfit(ptsb[:,1],ptsb[:,0],2); xab=np.polyval(cob,np.arange(H))
print('bare arm line',[(y,round(float(np.polyval(cob,y)),1)) for y in (580,620,660,700)])
armfront_b=(yy>=597)&(yy<712)&(xx>=xab[:,None]+1.0)
shirt_b=(shirt>0.5)&~armfront_b
Pb=soft(((bands|full|(shorts>0.5))&~armL)|shirt_b|glovehand)
np.save('w/Pc.npy',Pc.astype(np.float16)); np.save('w/Pb.npy',Pb.astype(np.float16))
def palemap(K,P,sk):
    w=(P*sk)[...,None]
    return K+w*(pale_of(K)-K)
Ac=palemap(Kc,Pc,skinness(Kc)); Ab=palemap(Kb,Pb,skinness(Kb))
save(Ac,'w/Kc_pale.png'); save(Ab,'w/Kb_pale.png')
print('ok')
