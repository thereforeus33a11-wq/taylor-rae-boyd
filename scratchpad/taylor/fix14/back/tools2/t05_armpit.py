# t05 (bare): warm the cool grey-mauve pale shade at the armpits / upper arms toward the pale-shade palette (216,168,139)
import sys; sys.path.insert(0,sys.path[0])
from geo import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04g.png'); C=L(D+'/stages2/C_t04g.png')
o=B.copy()
PS=np.array([216,168,139.]); COOL=np.array([210,172,150.])
for (x0,x1,y0,y1) in ((596,684,524,644),(986,1070,524,644)):
    blk=B[y0:y1,x0:x1]
    d=np.sqrt(((blk-COOL)**2).sum(-1))
    w=np.clip(1-(d-8)/26,0,1)
    # leave lines, band, background, tan alone
    l=lum(blk); keep=(l<150)|(blk[...,2]>blk[...,0]-25)
    w[keep]=0
    tgt=PS[None,None]*(l/PS.mean())[...,None]
    # feather the box edges
    fy=np.clip(np.minimum(np.arange(y1-y0),np.arange(y1-y0)[::-1])/4,0,1); fx=np.clip(np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/4,0,1)
    w=w*fy[:,None]*fx[None,:]
    o[y0:y1,x0:x1]=blk+w[...,None]*(tgt-blk)
    print('box',x0,y0,'mean w %.3f px>0.5: %d'%(w.mean(),(w>0.5).sum()))
# dark speck on the right-shoulder rim band edge (1057-1058, 523-525)
for x in (1056,1057,1058,1059):
    for y in (523,524,525):
        t=(y-522)/4.0; v=(1-t)*o[522,x]+t*o[526,x]
        if lum(o[y:y+1,x:x+1])[0,0]<lum(v[None,None])[0,0]-12: o[y,x]=v
        if np.abs(C[y,x]-B[y,x]).max()<3: C[y,x]=o[y,x]
S(o,D+'/stages2/B_t05.png'); S(C,D+'/stages2/C_t05.png')
