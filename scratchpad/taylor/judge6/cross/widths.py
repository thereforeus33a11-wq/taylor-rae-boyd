import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
cg={'front':(94,2415),'hl10':(100,2403),'hl1':(97,2460),'hr1':(121,2386),'hrp0':(132,2414),'bk0':(92,2437),'bk1':(103,2408)}
H=2321
def runs(row):
    r=[];st=None
    for i,v in enumerate(row):
        if v and st is None: st=i
        if not v and st is not None:
            if i-st>3: r.append((st,i-1))
            st=None
    if st is not None: r.append((st,len(row)-1))
    return r
for k in ['front','bk0','bk1','hl10','hl1','hr1','hrp0']:
    a=np.asarray(Image.open(files[k]).convert('RGB')).astype(int)
    bg=np.median(a[:20,:20].reshape(-1,3),axis=0)
    m=np.abs(a-bg).sum(2)>40
    c,g=cg[k]; sc=(g-c)/H
    print('==',k,'scale to front',round(1/sc,3))
    for yf in [650,800,950,1050,1150,1250,1350,1450,1600,1750,1900,2050,2200,2300]:
        y=round(c+(yf-94)*sc)
        rr=runs(m[y])
        print(yf,y,[(x0,x1,round((x1-x0+1)/sc)) for x0,x1 in rr])
