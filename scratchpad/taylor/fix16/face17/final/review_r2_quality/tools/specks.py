#!/usr/bin/env python3
"""specks.py: isolated off-colour pixels (1-3 px components) inside flat fills, in the changed head area. v17 and v14."""
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def run(p, ref, label):
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    b=np.asarray(Image.open(ref).convert('RGB')).astype(np.float32)
    chg=(a!=b).any(-1)
    Y=a@np.array([0.299,0.587,0.114],np.float32)
    med=np.stack([cv2.medianBlur(np.ascontiguousarray(a[...,k].astype(np.uint8)),5) for k in range(3)],-1).astype(np.float32)
    d=np.abs(a-med).max(-1)
    # flatness of the ring around: std of luma in 7x7 excluding center approx via blur of squares
    m1=cv2.blur(Y,(7,7)); m2=cv2.blur(Y*Y,(7,7)); sd=np.sqrt(np.maximum(m2-m1*m1,0))
    cand=(d>=22)&chg
    lab,n=ndi.label(cand,structure=np.ones((3,3)))
    out=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        m=lab[sl]==i+1; k=int(m.sum())
        if k>3: continue
        yy,xx=np.nonzero(m); y=int(yy.mean())+sl[0].start; x=int(xx.mean())+sl[1].start
        # ring flatness: take 9x9 window, remove the component dilated
        y0,y1,x0,x1=max(y-5,0),y+6,max(x-5,0),x+6
        w=a[y0:y1,x0:x1]; mm=np.zeros(w.shape[:2],bool)
        cm=np.zeros(a.shape[:2],bool); cm[sl]=m; cm=ndi.binary_dilation(cm,iterations=1)[y0:y1,x0:x1]
        ring=w[~cm]
        if ring.std(0).max()>6: continue   # not in a flat fill
        out.append((x,y,k,a[y,x].astype(int).tolist(),ring.mean(0).round().astype(int).tolist()))
    print(label,'isolated specks in flat fills:',len(out))
    for o in out: print('   (%d,%d) n=%d px %s fill %s'%o)
for k in ('clothed','bare'):
    run(T+f'fix16/face17/final/{k}_v17face.png',T+f'fix14/front/{k}_v14.png',k)
