import json, numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/review14/back_realism_r1'
b=np.array(Image.open(S+'/fix14/back/bare_v14a.png').convert('RGB'))
bc=np.array(Image.open(S+'/fix14/back/work/bare_clean.png').convert('RGB')).astype(int)
cc=np.array(Image.open(S+'/fix14/back/work/clothed_clean.png').convert('RGB')).astype(int)
d=json.load(open(S+'/fix14/back/work/freckles_dots.json'))
H,W,_=b.shape
acc=np.zeros((H,W),np.float32)
for k in ['butt_herleft','butt_herright']:
  for p in d[k]:
    x,y=int(round(p['x'])),int(round(p['y']))
    acc[y,x]+=1
den=cv2.GaussianBlur(acc,(0,0),15)*2500
np.save(R+'/den.npy',den)
x0,y0,x1,y1=560,880,1110,1300
sc=2
crop=cv2.resize(b[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST)
crop=(crop*0.6+255*0.4).astype(np.uint8).copy()
dd=cv2.resize(den[y0:y1,x0:x1],None,fx=sc,fy=sc)
cols={5:(0,200,0),15:(0,150,255),30:(200,0,200),50:(0,0,0),80:(120,60,0)}
for lv,colr in cols.items():
  m=(dd>=lv).astype(np.uint8)
  cs,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
  cv2.drawContours(crop,cs,-1,colr,2)
pale=((bc[...,1]>=160)&(bc[...,0]>200)&(bc[...,0]-bc[...,1]<52)).astype(np.uint8)[y0:y1,x0:x1]
pale=cv2.morphologyEx(pale,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
pale=cv2.resize(pale,None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST)
cs,_=cv2.findContours(pale,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
cs=[c for c in cs if len(c)>200]
cv2.drawContours(crop,cs,-1,(255,0,0),1)
hem=(np.abs(cc-bc).sum(-1)>40).astype(np.uint8)[y0:y1,x0:x1]
hem=cv2.morphologyEx(hem,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
hem=cv2.resize(hem,None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST)
cs,_=cv2.findContours(hem,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
cs=[c for c in cs if len(c)>200]
cv2.drawContours(crop,cs,-1,(0,0,255),1)
for gx in range(600,1110,50):
  cv2.putText(crop,str(gx),((gx-x0)*sc,14),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,0,0),1)
for gy in range(900,1300,50):
  cv2.putText(crop,str(gy),(2,(gy-y0)*sc),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,0,0),1)
Image.fromarray(crop).save(R+'/heat.png')
