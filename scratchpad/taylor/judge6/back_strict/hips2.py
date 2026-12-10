import numpy as np
from PIL import Image, ImageFilter, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
mids={'front':799,'s0':826,'s1':820,'s10':816,'q0':710}
cr={'front':1177,'s0':1234,'s1':1256,'s10':1249,'q0':970}
bg=np.array([202,202,202])
def solid(im):
    d=np.abs(im-bg).sum(2)
    b=Image.fromarray(np.where(d<=24,0,255).astype(np.uint8)).copy()
    ImageDraw.floodfill(b,(0,0),128); ImageDraw.floodfill(b,(b.width-1,0),128)
    ImageDraw.floodfill(b,(0,b.height-1),128); ImageDraw.floodfill(b,(b.width-1,b.height-1),128)
    a=np.array(b)
    return a!=128
import pickle
masks={}
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    m=solid(im); masks[k]=m
    Image.fromarray((m*255).astype(np.uint8)).save(f'mask_{k}.png')
    t,b=tops[k];H=b-t;c=cr[k];mx=mids[k]
    print('==',k,'H',H)
    for y in range(c-int(0.26*H),c+int(0.02*H),int(0.01*H)):
        row=m[y]; l=mx
        while l>0 and row[l-1]: l-=1
        r=mx
        while r<len(row)-1 and row[r+1]: r+=1
        print(f'  y{y} frac{(y-t)/H:.3f} l{l} r{r} n{(r-l)/H*1000:.0f}')
