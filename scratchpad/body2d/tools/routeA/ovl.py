import numpy as np, sys
from PIL import Image
A='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/A_layers2d'
lab=np.load(A+'/work/labels.npy'); pal=np.load(A+'/work/seg_pal.npy')
im=np.asarray(Image.open(A+'/src/clothed_front_v2.png').convert('RGB')).astype(np.float32)
x0,y0,x1,y1=map(int,sys.argv[1:5]); s=float(sys.argv[5]); out=sys.argv[6]; a=float(sys.argv[7]) if len(sys.argv)>7 else 0.55
c=im[y0:y1,x0:x1]; p=pal[lab[y0:y1,x0:x1]].astype(np.float32)
o=(c*(1-a)+p*a).astype(np.uint8)
side=np.concatenate([c.astype(np.uint8),o],1)
I=Image.fromarray(side)
I=I.resize((int(I.width*s),int(I.height*s)),Image.NEAREST if s>=1 else Image.LANCZOS)
I.save(A+'/work/'+out)
