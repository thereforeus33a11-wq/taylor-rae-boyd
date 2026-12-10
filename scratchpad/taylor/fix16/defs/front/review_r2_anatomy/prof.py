from rv import *
import numpy as np
def L_(k):
  a=np.asarray(img(k)).astype(float)
  return a, 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def hprof(k, xc, ys, half_w=10, track=True):
  a,L=L_(k); out=[]
  for y in ys:
    x0=int(round(xc(y)))-half_w; x1=int(round(xc(y)))+half_w
    row=L[y,x0:x1]
    bg=max(np.median(row[:4]),np.median(row[-4:]))
    d=bg-row; i=int(np.argmax(d)); m=d[i]
    if m<8: out.append((y,'-',round(m))); continue
    half=m/2; l=i
    while l>0 and d[l]>half: l-=1
    r=i
    while r<len(d)-1 and d[r]>half: r+=1
    fl = l+ (half-d[l])/(d[l+1]-d[l]+1e-9)
    fr = r-1 + (d[r-1]-half)/(d[r-1]-d[r]+1e-9)
    out.append((y,x0+i,round(m),round(fr-fl,2),tuple(int(v) for v in a[y,x0+i])))
  return out
