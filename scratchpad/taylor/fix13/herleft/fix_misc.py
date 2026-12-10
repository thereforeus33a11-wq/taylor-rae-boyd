import sys; sys.path.insert(0,'tools')
from lib import *
def outer_rim_mask(img, y0,y1,xlo,xhi,rim=3.5,thr=95):
    L=lum(img); m=np.zeros((H,W),bool)
    for y in range(y0,y1):
        xs=np.nonzero(L[y,xlo:xhi]<thr)[0]
        if len(xs)==0: continue
        runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1); oe=xlo+runs[0][-1]
        m[y,:oe+1]=True; m[y,oe+1:int(oe+1+rim)]=True
    return m
G=load('w/Gm2.png')
# pelvis front: lavender streak + over-wide rim inside the belly contour
reg=poly([(674,1022),(714,1022),(714,1102),(674,1102)])>0.5
keep=outer_rim_mask(G,1022,1102,655,700,rim=3.0)|(lum(G)<95)
keep=cv2.dilate(keep.astype(np.uint8)*(lum(G)<95).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)|outer_rim_mask(G,1022,1102,655,700,rim=3.0)
G,n=smooth_residue(G,reg,sigma=3.0,light_thr=6,keep_rim_from=keep); print('pelvis',n)
save(G,'w/Gm2.png')
G=load('w/Gm2.png')
box=poly([(693,1022),(707,1022),(707,1066),(693,1066)])>0.5
G=fill_from_surround(G,box,sigma=5.0)
save(G,'w/Gm2.png')
