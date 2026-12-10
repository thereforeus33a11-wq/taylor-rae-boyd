import sys; sys.path.insert(0,'tools')
from lib14 import *
from PIL import Image, ImageDraw
# sweep.py C.png B.png outdir : 3x tiles, clothed | bare side by side
C=load(sys.argv[1]); B=load(sys.argv[2]); od=sys.argv[3]
nb=(np.abs(C-np.array([201,201,202])).max(-1)>8)|(np.abs(B-np.array([201,201,202])).max(-1)>8)
tiles=[]
for y0 in range(20,2420,200):
    y1=min(y0+200,2420); xs=np.nonzero(nb[y0:y1].any(0))[0]
    if len(xs)==0: continue
    a,b=int(xs.min())-6,int(xs.max())+7; n=int(np.ceil((b-a)/320)); w=int(np.ceil((b-a)/n))
    for k in range(n): tiles.append((a+k*w,y0,min(a+(k+1)*w,b),y1))
def tile(img,x0,y0,x1,y1,sc=3):
    return Image.fromarray(np.clip(img[y0:y1,x0:x1]+0.5,0,255).astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
for i,(x0,y0,x1,y1) in enumerate(tiles):
    a=tile(C,x0,y0,x1,y1); b=tile(B,x0,y0,x1,y1)
    P=Image.new('RGB',(a.width*2+8,a.height+14),(255,0,255)); P.paste(a,(0,14)); P.paste(b,(a.width+8,14))
    ImageDraw.Draw(P).text((2,1),'C %d-%d x %d-%d'%(x0,x1,y0,y1),fill='white'); ImageDraw.Draw(P).text((a.width+10,1),'B',fill='white')
    P.save(od+'/s%02d.png'%i)
print(len(tiles))
