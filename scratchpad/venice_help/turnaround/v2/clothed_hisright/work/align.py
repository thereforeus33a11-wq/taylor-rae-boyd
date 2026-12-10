import sys, numpy as np
from PIL import Image
# usage: align.py out.png  -> estimate scale+shift of out (2048) vs input crop (640 -> 2048)
src = np.asarray(Image.open('work/crop_side_640.png').convert('L')).astype(float)
out = np.asarray(Image.open(sys.argv[1]).convert('L').resize((640,640), Image.LANCZOS)).astype(float)
def score(a, b, region):
    y0,y1,x0,x1 = region
    return np.abs(a[y0:y1,x0:x1]-b[y0:y1,x0:x1]).mean()
regions = {'hair_back':(40,330,20,250), 'shirt':(450,630,150,500), 'all':(0,640,0,640)}
best=None
for s in [0.97,0.98,0.99,1.0,1.01,1.02,1.03]:
    sz=round(640*s)
    o = np.asarray(Image.open(sys.argv[1]).convert('L').resize((sz,sz), Image.LANCZOS)).astype(float)
    for dx in range(-16,17,2):
        for dy in range(-16,17,2):
            # place o so that o's center maps with shift
            off = (sz-640)//2
            ys = off+dy; xs = off+dx
            if ys<0 or xs<0 or ys+640>sz: 
                # pad
                P = np.full((sz+64, sz+64), 177.0); P[32:32+sz,32:32+sz]=o
                c = P[32+ys:32+ys+640, 32+xs:32+xs+640]
            else:
                P = np.full((sz+64, sz+64), 177.0); P[32:32+sz,32:32+sz]=o
                c = P[32+ys:32+ys+640, 32+xs:32+xs+640]
            if c.shape!=(640,640): continue
            sc = score(src,c,regions['hair_back'])+score(src,c,regions['shirt'])
            if best is None or sc<best[0]: best=(sc,s,dx,dy)
print('best', best, 'identity', score(src,out,regions['hair_back'])+score(src,out,regions['shirt']))
