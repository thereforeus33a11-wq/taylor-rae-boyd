import sys
from PIL import Image, ImageDraw
import numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/review14/front_linework_r1'
T=240; sc=3
for n in ['clothed','bare']:
    im=Image.open(S+'/fix14/front/%s_v14a.png'%n).convert('RGB')
    a=np.asarray(im).astype(int)
    bg=np.median(a[5:50,5:50].reshape(-1,3),0)
    m=np.abs(a-bg).max(2)>14
    ys,xs=np.where(m); print(n,'bbox',xs.min(),ys.min(),xs.max(),ys.max(),'bg',bg)
    x0=(xs.min()//20)*20; y0=0
    cnt=0
    for ty in range(0,ys.max()+1,T-20):
        for tx in range(x0,xs.max()+1,T-20):
            frac=m[ty:ty+T,tx:tx+T].mean()
            if frac<0.03: continue
            c=im.crop((tx,ty,tx+T,ty+T)).resize((T*sc,T*sc),Image.NEAREST)
            P=Image.new('RGB',(T*sc+36,T*sc+16),'white'); P.paste(c,(36,16)); d=ImageDraw.Draw(P)
            for x in range((tx//20+1)*20,tx+T,20):
                X=36+(x-tx)*sc; d.line([(X,16),(X,P.height)],fill=(0,160,255) if x%100 else (255,0,255)); d.text((X+1,2),str(x),fill='black')
            for y in range((ty//20+1)*20,ty+T,20):
                Y=16+(y-ty)*sc; d.line([(36,Y),(P.width,Y)],fill=(0,160,255) if y%100 else (255,0,255)); d.text((1,Y-5),str(y),fill='black')
            P.save(R+'/t/%s_%04d_%04d.png'%(n[0],ty,tx)); cnt+=1
    print(n,cnt)
