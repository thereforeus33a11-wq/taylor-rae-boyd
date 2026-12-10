import sys; sys.path.insert(0,'tools')
from lib import *
def outer_rim_mask(img, y0,y1,xlo,xhi,rim=3.5):
    L=lum(img); m=np.zeros((H,W),bool)
    for y in range(y0,y1):
        xs=np.nonzero(L[y,xlo:xhi]<95)[0]
        if len(xs)==0: continue
        runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1); oe=xlo+runs[0][-1]
        m[y,:oe+1]=True; m[y,oe+1:int(oe+1+rim)]=True
    return m
for f,y0 in [('w/C1a.png',611),('w/Gm2.png',584)]:
    img=load(f)
    reg=poly([(655,y0),(712,y0),(712,646),(655,646)])>0.5
    keep=outer_rim_mask(img,y0,646,648,700)
    # also never touch the shirt in the clothed
    keep|=(mask('shirt')>0.2)
    out,n=smooth_residue(img,reg,sigma=3.5,light_thr=10,keep_rim_from=keep)
    print(f,n); save(out,f)
