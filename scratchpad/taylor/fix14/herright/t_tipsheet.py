import sys; sys.path.insert(0,'tools')
from lib14 import *
from PIL import Image, ImageDraw
nm=sys.argv[1]; out=sys.argv[2]; minpx=int(sys.argv[3]) if len(sys.argv)>3 else 5
I=load('w/s9i_%s.png'%nm); T=np.load('w/tips_%s.npy'%nm)
n,lab,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(T.astype(np.uint8),np.ones((5,5),np.uint8)),connectivity=8)
tiles=[]
for i in range(1,n):
    m=T&(lab==i)
    if m.sum()<minpx: continue
    cx,cy=int(cen[i,0]),int(cen[i,1]); x0,y0=cx-16,cy-16
    im=Image.fromarray(np.clip(I[y0:y0+32,x0:x0+32]+0.5,0,255).astype(np.uint8)).resize((224,224),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for y,x in zip(*np.nonzero(m[y0:y0+32,x0:x0+32])): d.rectangle([x*7,y*7,x*7+6,y*7+6],outline=(255,0,0))
    d.text((2,2),'%s %d,%d'%(nm,cx,cy),fill=(0,0,255)); tiles.append(im)
cols=8; rows=(len(tiles)+cols-1)//cols
P=Image.new('RGB',(cols*228,rows*228),(255,0,255))
for i,t in enumerate(tiles): P.paste(t,((i%cols)*228,(i//cols)*228))
P.save(out); print(len(tiles))
