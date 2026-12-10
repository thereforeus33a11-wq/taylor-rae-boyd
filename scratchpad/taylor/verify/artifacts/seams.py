import numpy as np, sys
from PIL import Image
v=sys.argv[1]; T=int(sys.argv[2]) if len(sys.argv)>2 else 20; L=int(sys.argv[3]) if len(sys.argv)>3 else 12
a=np.asarray(Image.open(f"/home/user/kyoko-agent/taylor/v3/{v}.png").convert("RGB")).astype(int)
def runs(mask, axis):
    out=[]
    if axis==0: # horizontal runs along rows
        for y in range(mask.shape[0]):
            r=mask[y]; 
            if r.sum()<L: continue
            d=np.diff(np.concatenate([[0],r.astype(int),[0]]))
            s=np.where(d==1)[0]; e=np.where(d==-1)[0]
            for a0,b0 in zip(s,e):
                if b0-a0>=L: out.append((a0,y,b0,y))
    else:
        for x in range(mask.shape[1]):
            r=mask[:,x]
            if r.sum()<L: continue
            d=np.diff(np.concatenate([[0],r.astype(int),[0]]))
            s=np.where(d==1)[0]; e=np.where(d==-1)[0]
            for a0,b0 in zip(s,e):
                if b0-a0>=L: out.append((x,a0,x,b0))
    return out
# horizontal seams: step between row y-1 and y
dy=np.abs(np.diff(a,axis=0)).sum(2)  # dy[y]= |a[y+1]-a[y]|
step=np.zeros(a.shape[:2],bool)
step[2:-1]= (dy[1:-1]>T) & (dy[:-2]<T/3) & (dy[2:]<T/3)
h=runs(step,0)
dx=np.abs(np.diff(a,axis=1)).sum(2)
stepx=np.zeros(a.shape[:2],bool)
stepx[:,2:-1]=(dx[:,1:-1]>T)&(dx[:,:-2]<T/3)&(dx[:,2:]<T/3)
vv=runs(stepx,1)
print(v,'H seams',len(h)); 
for r in h: print(' H',r)
print(v,'V seams',len(vv))
for r in vv: print(' V',r)
