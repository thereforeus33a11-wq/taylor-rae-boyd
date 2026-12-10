import numpy as np
from PIL import Image, ImageFilter
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
mids={'front':799,'s0':826,'s1':820,'s10':816,'q0':710}
cr={'front':1177,'s0':1234,'s1':1256,'s10':1249,'q0':970}
bg=np.array([202,202,202])
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    m=np.abs(im-bg).sum(2)>30
    t,b=tops[k];H=b-t;c=cr[k];mx=mids[k]
    ws=[]
    for y in range(c-int(0.25*H),c+int(0.03*H)):
        row=m[y]; l=mx
        while l>0 and row[l-1]: l-=1
        r=mx
        while r<len(row)-1 and row[r+1]: r+=1
        ws.append((y,l,r,r-l))
    # print every 20 rows
    print('==',k,'H',H)
    for y,l,r,w in ws[::int(0.012*H)]:
        print(f'  y{y} frac{(y-t)/H:.3f} l{l} r{r} w{w} n{w/H*1000:.0f}')
