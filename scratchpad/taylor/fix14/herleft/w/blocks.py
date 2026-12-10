import numpy as np, cv2, sys
from PIL import Image, ImageDraw
pairs=sys.argv[1]; out=sys.argv[2]; boxes=[tuple(map(int,b.split(','))) for b in sys.argv[3:]]
a13,a14=pairs.split(':')
A=np.array(Image.open(a13).convert('RGB')); B=np.array(Image.open(a14).convert('RGB'))
tiles=[]
for (x,y) in boxes:
    x0,y0=x-16,y-16; x1,y1=x+48,y+48
    ca=cv2.resize(A[y0:y1,x0:x1],None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST)
    cb=cv2.resize(B[y0:y1,x0:x1],None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST)
    t=np.concatenate([ca,np.full((ca.shape[0],4,3),255,np.uint8),cb],1)
    t=np.concatenate([np.full((14,t.shape[1],3),255,np.uint8),t],0)
    im=Image.fromarray(t); ImageDraw.Draw(im).text((2,1),'%d,%d'%(x,y),fill=(255,0,0)); tiles.append(np.array(im))
rows=[np.concatenate(tiles[i:i+3]+[np.full_like(tiles[0],255)]*(3-len(tiles[i:i+3])),1) for i in range(0,len(tiles),3)]
Image.fromarray(np.concatenate(rows,0)).save(out)
