import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
mids={'front':799,'s0':826,'s1':820,'s10':816,'q0':710}
cr={'front':1177,'s0':1234,'s1':1256,'s10':1249,'q0':970}
from PIL import ImageFilter
bg=np.array([202,202,202])
res={}
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    m=np.abs(im-bg).sum(2)>30
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)))>0
    t,b=tops[k];H=b-t;c=cr[k];L=b-c;mx=mids[k]
    out=[]
    for kk in [-0.30,-0.22,-0.15,-0.08,0.0,0.05,0.12,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9]:
        y=int(c+kk*L)
        row=m[y]
        if kk<=0:
            # run containing mid
            l=mx
            while l>0 and row[l-1]: l-=1
            r=mx
            while r<len(row)-1 and row[r+1]: r+=1
            out.append((kk,'body',round((r-l)/H*1000)))
        else:
            # left leg: first run left of mid; right leg right of mid
            l=mx
            while not row[l]: l-=1
            le=l
            while row[l-1]: l-=1
            r=mx
            while not row[r]: r+=1
            rs=r
            while row[r+1]: r+=1
            out.append((kk,'legs',round((le-l)/H*1000),round((r-rs)/H*1000)))
    res[k]=out
for i in range(len(res['front'])):
    print(res['front'][i][0], ' | '.join(f"{k}:{res[k][i][2:]}" for k in res))
