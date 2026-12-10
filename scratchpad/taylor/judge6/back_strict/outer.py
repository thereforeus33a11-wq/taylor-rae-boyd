import numpy as np
from PIL import Image
crown={'front':98,'s0':104,'s1':131,'s10':98,'q0':87}
sole={'front':2414,'s0':2436,'s1':2406,'s10':2427,'q0':1962}
mids={'front':799,'s0':826,'s1':820,'s10':816,'q0':710}
FH=sole['front']-crown['front']
def outer(k,yf):
    m=np.array(Image.open(f'mask_{k}.png'))>0
    s=(sole[k]-crown[k])/FH
    y=int(crown[k]+(yf-crown['front'])*s)
    row=m[y]; mx=mids[k]
    # find body: walk from mid outward; if mid is background (between legs), jump to the legs
    l=mx
    while not row[l]: l-=1
    while row[l-1]: l-=1
    r=mx
    while not row[r]: r+=1
    while row[r+1]: r+=1
    return (r-l)/s, l, r, y
for yf in [900,950,1000,1050,1100,1130,1160,1190,1220,1260,1300,1400,1500]:
    print(yf, ' '.join(f"{k}:{outer(k,yf)[0]:.0f}" for k in ['front','s0','s1','s10','q0']))
