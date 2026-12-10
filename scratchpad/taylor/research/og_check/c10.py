import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from fk3 import analyse
f='9a2d88df-image.jpg'
for name,box,xr in [('L',(300,1700,1000,2250),range(300,1000,60)),('R',(1000,1850,1600,2300),range(1000,1600,60))]:
    A=analyse(f,box); x0,y0,_,_=box
    signed=np.load('signed_p1_%s.npy'%name); valid=np.load('valid_p1_%s.npy'%name)&A['valid']; hemd=np.load('hemd_p1_%s.npy'%name)
    my,mx=A['mins']; my=my-y0; mx=mx-x0
    keep=valid[my,mx]&(signed[my,mx]<100)
    my,mx=my[keep],mx[keep]
    print('==',name,'dots',len(my))
    print(' x-bins (60px):',[ (xb,int(((mx+x0>=xb)&(mx+x0<xb+60)).sum())) for xb in xr])
    pale=valid&(signed<0)
    for a,b in [(0,20),(20,40),(40,60),(60,80),(80,120),(120,200)]:
        m=pale&(hemd>=a)&(hemd<b)
        if m.sum()<300: continue
        print(' hem dist %3d-%3d: dots/2500 %.2f  cov %.1f%%'%(a,b,m[my,mx].sum()/m.sum()*2500,A['good'][m].mean()*100))
