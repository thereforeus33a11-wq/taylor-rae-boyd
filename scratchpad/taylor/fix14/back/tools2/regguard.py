# Regression guard (DECISIONS A): diff v14 vs a reference; changed regions; ink that got lighter.
import sys, numpy as np, cv2
from PIL import Image
new,ref,out=sys.argv[1],sys.argv[2],sys.argv[3]
a=np.array(Image.open(ref).convert('RGB')).astype(int); b=np.array(Image.open(new).convert('RGB')).astype(int)
assert a.shape==b.shape, (a.shape,b.shape)
d=np.abs(a-b).max(-1)
TH=int(sys.argv[4]) if len(sys.argv)>4 else 0
ch=d>TH
L=lambda x: 0.299*x[...,0]+0.587*x[...,1]+0.114*x[...,2]
la,lb=L(a),L(b)
inkA=la<90
lighter=inkA&(lb-la>40)
print('changed px',ch.sum(),' ink(<90) in ref:',inkA.sum(),' ink that got >40 lighter:',lighter.sum(),
      ' ink gained (new<90 where ref>=90):',((lb<90)&~inkA).sum())
k=cv2.dilate(ch.astype(np.uint8),np.ones((15,15),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(k,8)
rows=[]
for i in range(1,n):
    x,y,w,h,_=st[i]
    m=(lab==i)&ch
    li=(lab==i)&lighter
    rows.append((y,x,w,h,int(m.sum()),int(li.sum()),float(d[m].max())))
rows.sort()
for r in rows: print('  box x%d-%d y%d-%d  changed %d  ink-lighter %d  maxdiff %.0f'%(r[1],r[1]+r[2],r[0],r[0]+r[3],r[4],r[5],r[6]))
# diff image: changed = red, ink lighter = blue, ink gained = green, on a faded base
base=(b*0.35+255*0.65).astype(np.uint8)
base[ch]=(255,80,80); base[(lb<90)&~inkA]=(0,170,0); base[lighter]=(0,0,255)
Image.fromarray(base).resize((b.shape[1]//2,b.shape[0]//2),Image.NEAREST).save(out)
np.save(out.replace('.png','_lighter.npy'),lighter)
