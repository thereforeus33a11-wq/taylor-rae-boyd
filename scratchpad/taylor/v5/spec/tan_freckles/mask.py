import sys
import numpy as np
from PIL import Image
src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); out=sys.argv[6]; thr=float(sys.argv[7]) if len(sys.argv)>7 else 0.74
im=np.array(Image.open(src).convert('RGB').crop((x0,y0,x1,y1))).astype(float)
R,G,B=im[...,0],im[...,1],im[...,2]
skin=(R>150)&(R>G+15)&(G>B)
gr=G/np.maximum(R,1)
pale=skin&(gr>thr)
dark=(R<110)&(G<100)&(B<100)&(abs(R-B)<50)
vis=im.copy()*0.35
vis[pale]=[255,255,0]
vis[skin&~pale]=[200,80,40]
vis[dark]=[0,0,0]
Image.fromarray(vis.astype(np.uint8)).save(out)
