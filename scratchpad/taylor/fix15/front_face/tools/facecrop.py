"""python facecrop.py out.png tile cols files...  -> face crops normalised by iris positions (square 3.4*ipd, eyes at 38%)"""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw
def irises(im):
    R,G,B=[im[...,i].astype(int) for i in range(3)]
    aq=((G-R>70)&(B-R>70)&(G>150)).astype(np.uint8)
    h=im.shape[0]; aq[:int(h*0.12)]=0; aq[int(h*0.62):]=0
    k=max(3,int(im.shape[1]/800*7)); aq=cv2.morphologyEx(aq,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(aq,8)
    c=sorted([(st[i,4],cen[i]) for i in range(1,n)],key=lambda t:-t[0])[:2]
    c=sorted(c,key=lambda t:t[1][0]); return c[0][1],c[1][1]
out,tile,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); files=sys.argv[4:]
rows=(len(files)+cols-1)//cols
P=Image.new('RGB',(cols*tile,rows*(tile+16)),'white'); d=ImageDraw.Draw(P)
for i,f in enumerate(files):
    im=np.asarray(Image.open(f).convert('RGB'))
    L,Rr=irises(im); mid=(L+Rr)/2; ipd=np.hypot(*(Rr-L)); s=3.4*ipd
    x0,y0=mid[0]-s/2, mid[1]-0.40*s
    c=Image.fromarray(im).crop((int(x0),int(y0),int(x0+s),int(y0+s))).resize((tile,tile),Image.LANCZOS)
    dd=ImageDraw.Draw(c); dd.line([(tile//2,0),(tile//2,tile)],fill=(255,0,255))
    x,y=(i%cols)*tile,(i//cols)*(tile+16); P.paste(c,(x,y+16)); d.text((x+2,y+2),f"{i}:{f.split('/')[-1][:48]}",fill='black')
P.save(out)
