import sys
from PIL import Image, ImageDraw
import numpy as np
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herright/'
A=Image.open(F+'clothed_v13.png').convert('RGB'); B=Image.open(F+'bare_v13.png').convert('RGB')
a=np.array(A).astype(int); b=np.array(B).astype(int)
bg=np.array([202,202,203])
m=(np.abs(a-bg).max(2)>12)|(np.abs(b-bg).max(2)>12)
T=200; S=3; step=180
def lab(im,x0,y0):
    d=ImageDraw.Draw(im)
    for x in range((x0//50+1)*50,x0+T,50):
        X=(x-x0)*S; d.line([(X,0),(X,6)],fill=(255,0,255)); d.text((X+2,0),str(x),fill=(255,0,255))
    for y in range((y0//50+1)*50,y0+T,50):
        Y=(y-y0)*S; d.line([(0,Y),(6,Y)],fill=(255,0,255)); d.text((0,Y+2),str(y),fill=(255,0,255))
    return im
out=[]
for y0 in range(0,2420,step):
    band=m[y0:y0+T]
    xs=np.where(band.any(0))[0]
    if len(xs)==0: continue
    x_lo=max(0,xs.min()-10); x_hi=min(1664,xs.max()+10)
    n=max(1,int(np.ceil((x_hi-x_lo-T)/step))+1)
    for i in range(n):
        x0=x_lo+i*step
        if x0+T>x_hi and i>0: x0=x_hi-T
        ta=lab(A.crop((x0,y0,x0+T,y0+T)).resize((T*S,T*S),Image.LANCZOS),x0,y0)
        tb=lab(B.crop((x0,y0,x0+T,y0+T)).resize((T*S,T*S),Image.LANCZOS),x0,y0)
        P=Image.new('RGB',(T*S*2+10,T*S),'white'); P.paste(ta,(0,0)); P.paste(tb,(T*S+10,0))
        fn='t/t_%04d_%04d.png'%(y0,x0); P.save(fn); out.append(fn)
print(len(out)); print('\n'.join(out))
