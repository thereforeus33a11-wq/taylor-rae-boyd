"""last-pass cleanups on the assembled images (found in the 3x sweep)"""
import sys; sys.path.insert(0,'tools')
from lib import *
from lib import _g1d
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def common(a):
    # stray thin dark line across the back of the thigh (both images)
    box=np.zeros((H,W),bool); box[1398:1404,924:957]=True
    a=fill_from_surround(a,box,sigma=4.0,feather_px=0.8)
    return a
def bare(a):
    a=common(a)
    sk=skinness(a)>0.25
    # chest/breast: faint reddish specks from the base (spec: no freckles or marks on the chest)
    reg=(poly([(648,515),(835,470),(840,665),(648,665)])>0.5)&sk
    a,n1=despeckle(a,reg,thr=5,maxarea=24,k=9)
    # speck beside the thumb / index finger
    reg=np.zeros((H,W),bool); reg[1252:1280,832:862]=True; reg&=sk
    a,n2=despeckle(a,reg,thr=6,maxarea=24,k=9)
    print('bare specks',int(n1),int(n2))
    return a
def clothed(a, ft_near, A):
    a=common(a)
    # over-bright white flash where the near-foot rim band meets the strap tip: tone it to the rim colour
    box=np.zeros((H,W),bool); box[2316:2324,736:752]=True
    hot=box&(a.min(-1)>232)
    a[hot]=a[hot]*0.35+np.array([226,208,203],np.float32)*0.65
    print('clothed rim flash px',int(hot.sum()))
    # light chip in the glove's lower-left corner ink, and a faint smudge on the thigh below the pinky
    a[1201,837]=np.array([52,20,14],np.float32)
    box=np.zeros((H,W),bool); box[1262:1271,846:855]=True
    a=fill_from_surround(a,box,sigma=3.0,feather_px=0.8)
    # shorts front: dark dash left on the seam where the rebuilt contour fill meets the denim (x 687-689)
    n=0
    for y in range(1106,1150):
        for x in (687,688,689):
            l,r=a[y,x-1],a[y,x+1]; L=lum(a[y:y+1,x:x+1])[0,0]
            if L<min(lum(l[None,None])[0,0],lum(r[None,None])[0,0])-12:
                a[y,x]=(l+r)/2; n+=1
    print('shorts seam dash px',n)
    return a
if __name__=='__main__':
    b=bare(load('w/bare_pre.png')); save(b,'w/bare_post.png')
    c=clothed(load('w/clothed_pre.png'),None,None); save(c,'w/clothed_post.png')
