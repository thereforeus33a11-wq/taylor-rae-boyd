import sys, numpy as np
from PIL import Image, ImageDraw
# usage: gmap.py src x0 y0 x1 y1 scale out  -> false colour map of G/R ratio for skin-ish pixels
src,x0,y0,x1,y1,sc,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
a=np.asarray(Image.open(src).convert('RGB')).astype(float)[y0:y1,x0:x1]
R,G,B=a[...,0]+1e-3,a[...,1],a[...,2]
gr=G/R; br=B/R; lum=a.mean(-1)
skin=(R>a[...,2]+25)&(R>80)
# map gr from 0.55..0.95 to colour ramp
t=np.clip((gr-0.55)/0.40,0,1)
ramp=np.array([[90,40,0],[200,90,0],[255,200,0],[120,255,120],[0,200,255],[255,255,255]],float)
idx=t*(len(ramp)-1); i0=np.floor(idx).astype(int); i1=np.minimum(i0+1,len(ramp)-1); f=(idx-i0)[...,None]
col=ramp[i0]*(1-f)+ramp[i1]*f
col[~skin]=a[~skin]*0.3
im=Image.fromarray(col.astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
d=ImageDraw.Draw(im)
g=20
for gx in range((x0//g+1)*g,x1,g):
    X=(gx-x0)*sc; d.line([(X,0),(X,im.height)],fill=(255,0,255)); d.text((X+2,2),str(gx),fill=(255,255,255))
for gy in range((y0//g+1)*g,y1,g):
    Y=(gy-y0)*sc; d.line([(0,Y),(im.width,Y)],fill=(255,0,255)); d.text((2,Y+2),str(gy),fill=(255,255,255))
im.save(out)
