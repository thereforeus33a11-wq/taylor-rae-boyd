import sys
from PIL import Image
import numpy as np
def crop(im,box,s=2,b=1.0):
    c=im.crop(box); c=c.resize((c.width*s,c.height*s),Image.NEAREST)
    if b!=1:
        a=np.asarray(c).astype(float)*b; c=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    return c
def sheet(ims,box,out,s=2,bs=(1,)):
    rows=[crop(im,box,s,b) for im in ims for b in bs]
    W=sum(r.width for r in rows); H=rows[0].height
    o=Image.new('RGB',(W+8*len(rows),H),(255,0,0)); x=0
    for r in rows: o.paste(r,(x,0)); x+=r.width+8
    o.save(out)
if __name__=='__main__':
    paths=sys.argv[1].split(','); box=tuple(map(int,sys.argv[2].split(','))); out=sys.argv[3]
    s=int(sys.argv[4]) if len(sys.argv)>4 else 2
    bs=tuple(map(float,sys.argv[5].split(','))) if len(sys.argv)>5 else (1,)
    sheet([Image.open(p).convert('RGB') for p in paths],box,out,s,bs)
