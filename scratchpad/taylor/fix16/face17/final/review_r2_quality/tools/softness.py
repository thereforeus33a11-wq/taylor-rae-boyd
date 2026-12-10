#!/usr/bin/env python3
"""softness.py: per-tile content-normalised sharpness (Laplacian energy / gradient energy) over the changed head
region, v17 vs v14. Writes a heat overlay and a JSON of soft tiles. Usage: softness.py kind(c|b) out_prefix"""
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
k=sys.argv[1]; out=sys.argv[2]
P={'c':(T+'fix16/face17/final/clothed_v17face.png',T+'fix14/front/clothed_v14.png'),
   'b':(T+'fix16/face17/final/bare_v17face.png',T+'fix14/front/bare_v14.png')}[k]
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2], a
l17,a17=L(P[0]); l14,a14=L(P[1])
m=np.asarray(Image.open(T+'fix16/face17/final/head_mask.png'))>0
chg=(a17!=a14).any(-1)
def stats(l):
    gx=cv2.Sobel(l,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(l,cv2.CV_32F,0,1,ksize=3)/8
    g2=gx*gx+gy*gy
    lap=cv2.Laplacian(l,cv2.CV_32F,ksize=1)
    return g2,lap*lap
g17,q17=stats(l17); g14,q14=stats(l14)
S=16; rows=[]
for y0 in range(0,480,S):
    for x0in in [0]:
        pass
    for x0 in range(600,1030,S):
        sl=(slice(y0,y0+S),slice(x0,x0+S))
        if chg[sl].mean()<0.3: continue
        G=g17[sl].mean(); Q=q17[sl].mean()
        if G<20: continue
        rows.append(dict(x=x0,y=y0,G=float(G),ratio=float(Q/G),chg=float(chg[sl].mean())))
# reference distribution from v14 over the same mask area (all tiles with G>=20)
ref=[]
for y0 in range(0,480,S):
    for x0 in range(600,1030,S):
        sl=(slice(y0,y0+S),slice(x0,x0+S))
        if m[sl].mean()<0.3: continue
        G=g14[sl].mean()
        if G<20: continue
        ref.append(float(q14[sl].mean()/G))
ref=np.array(ref); p10=float(np.percentile(ref,10)); p25=float(np.percentile(ref,25)); med=float(np.median(ref))
r17=np.array([r['ratio'] for r in rows])
print(f'v14 tile ratio p10 {p10:.2f} p25 {p25:.2f} med {med:.2f} (n={len(ref)});  v17 changed tiles med {np.median(r17):.2f} p10 {np.percentile(r17,10):.2f} n={len(rows)}')
soft=[r for r in rows if r['ratio']<p10]
soft.sort(key=lambda r:r['ratio'])
for r in soft: print('  soft tile x%d-%d y%d-%d ratio %.2f G %.0f chg %.2f'%(r['x'],r['x']+S,r['y'],r['y']+S,r['ratio'],r['G'],r['chg']))
json.dump(dict(p10=p10,p25=p25,med=med,soft=soft,rows=rows),open(out+'.json','w'))
im=Image.fromarray(a17.astype(np.uint8)).crop((600,0,1030,480)).resize((430*3,480*3),Image.NEAREST)
d=ImageDraw.Draw(im)
for r in soft:
    X=(r['x']-600)*3; Y=r['y']*3
    d.rectangle([X,Y,X+S*3-1,Y+S*3-1],outline=(255,0,255),width=3)
im.save(out+'.png'); print(out+'.png')
