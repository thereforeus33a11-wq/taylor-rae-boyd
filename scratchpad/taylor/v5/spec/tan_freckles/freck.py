import sys
import numpy as np
from PIL import Image, ImageFilter
from collections import deque
src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); drop=float(sys.argv[6]) if len(sys.argv)>6 else 0.72
img=Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
a=np.array(img).astype(float)
bg=np.array(img.filter(ImageFilter.MedianFilter(15))).astype(float)
lum=a.mean(2); bgl=bg.mean(2)
skin=(bg[...,0]>150)&(bg[...,0]>bg[...,1]+15)
dark=(lum<bgl*drop)&skin
H,W=dark.shape
seen=np.zeros_like(dark)
comps=[]
for y in range(H):
  for x in range(W):
    if dark[y,x] and not seen[y,x]:
      q=deque([(y,x)]); seen[y,x]=1; pts=[]
      while q:
        cy,cx=q.popleft(); pts.append((cy,cx))
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
          ny,nx=cy+dy,cx+dx
          if 0<=ny<H and 0<=nx<W and dark[ny,nx] and not seen[ny,nx]:
            seen[ny,nx]=1; q.append((ny,nx))
      comps.append(pts)
sizes=[]; cols=[]; cents=[]
for pts in comps:
  n=len(pts)
  if n<3 or n>400: continue
  ys=[p[0] for p in pts]; xs=[p[1] for p in pts]
  h=max(ys)-min(ys)+1; w=max(xs)-min(xs)+1
  if max(h,w)>30: continue  # lines
  if max(h,w)/max(1,min(h,w))>3.5: continue
  d=np.sqrt(n*4/np.pi)
  sizes.append(d)
  c=a[ys,xs]; core=c[c.mean(1)<=np.percentile(c.mean(1),40)]
  cols.append(np.median(core,0))
  cents.append((np.mean(xs)+x0, np.mean(ys)+y0))
sizes=np.array(sizes)
print('count',len(sizes),'area px',(x1-x0)*(y1-y0))
if len(sizes):
  print('diam px percentiles 10/50/90/max', np.percentile(sizes,[10,50,90,100]).round(1))
  m=np.median(np.array(cols),0).astype(int); print('median core colour #%02x%02x%02x'%tuple(m))
  dk=np.percentile(np.array(cols).mean(1),10); 
  cc=np.array(cols); d=cc[cc.mean(1)<=dk]; print('darkest 10%% colour #%02x%02x%02x'%tuple(np.median(d,0).astype(int)))
  lt=cc[cc.mean(1)>=np.percentile(cc.mean(1),80)]; print('lightest 20%% colour #%02x%02x%02x'%tuple(np.median(lt,0).astype(int)))
  np.save(sys.argv[7] if len(sys.argv)>7 else 'cents.npy', np.array(cents))
