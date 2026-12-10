import sys
from PIL import Image
import numpy as np
src, x0,y0,x1,y1, scale, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
lo=float(sys.argv[8]) if len(sys.argv)>8 else 150; hi=float(sys.argv[9]) if len(sys.argv)>9 else 240
im = np.asarray(Image.open(src).convert('RGB').crop((x0,y0,x1,y1))).astype(float)
r,g,b = im[...,0],im[...,1],im[...,2]
L = 0.3*r+0.59*g+0.11*b
skin = (r>g+15)&(g>b)&(r>120)
t = np.clip((L-lo)/(hi-lo),0,1)
# colormap: blue->green->yellow->red
import colorsys
cm = np.zeros(im.shape)
for i,(c) in enumerate([(0,0,0.5),(0,0.6,1),(0,0.8,0),(1,1,0),(1,0.4,0),(1,1,1)]):
    pass
stops=np.array([[0,0,128],[0,150,255],[0,200,0],[255,255,0],[255,100,0],[255,255,255]],float)
idx=t*(len(stops)-1); i0=np.floor(idx).astype(int).clip(0,len(stops)-2); f=(idx-i0)[...,None]
cm=stops[i0]*(1-f)+stops[i0+1]*f
gray=np.repeat((L/2)[...,None],3,2)
outim=np.where(skin[...,None],cm,gray).astype(np.uint8)
o=Image.fromarray(outim); o=o.resize((int(o.width*scale),int(o.height*scale)),Image.NEAREST); o.save(out); print(out,o.size)
