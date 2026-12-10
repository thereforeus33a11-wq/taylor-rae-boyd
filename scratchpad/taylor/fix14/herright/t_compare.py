# compare sheets v13 vs v14a (clothed and bare): whole figure + head, chest, navel, hip/hand, knee/far leg, feet.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from PIL import Image, ImageDraw
C=load(sys.argv[1]); B=load(sys.argv[2]); out=sys.argv[3]
C3=C13(); B3=B13()
def im(a): return Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8))
def panel(imgs,labels,box,sc):
    x0,y0,x1,y1=box; tiles=[]
    for a in imgs: tiles.append(im(a[y0:y1,x0:x1]).resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS if sc<1 else Image.NEAREST))
    w=tiles[0].width; h=tiles[0].height
    T=Image.new('RGB',(w*len(tiles)+6*(len(tiles)-1),h+18),(40,40,40))
    for k,(t,l) in enumerate(zip(tiles,labels)):
        T.paste(t,(k*(w+6),18)); ImageDraw.Draw(T).text((k*(w+6)+4,3),l,fill=(255,255,255))
    return T
crops={'whole':((0,0,W,H),0.3),'head':((640,20,1020,460),1.5),'chest':((760,420,1030,700),2),
       'navel':((880,820,1010,960),4),'hiphand':((630,980,1000,1300),1.6),'kneefarleg':((680,1400,1000,1950),1.0),
       'feet':((660,2150,1060,2420),1.4)}
paths=[]
for nm,(box,sc) in crops.items():
    T=panel([C3,C,B3,B],['clothed v13','clothed v14a','bare v13','bare v14a'],box,sc)
    p='%s/compare_%s.png'%(out,nm); T.save(p); paths.append(p); print(p,T.size)
