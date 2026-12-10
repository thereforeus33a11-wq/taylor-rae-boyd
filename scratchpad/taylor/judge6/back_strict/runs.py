import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
def runs(row):
    r=[];st=None
    for i,v in enumerate(row):
        if v and st is None: st=i
        if not v and st is not None:
            if i-st>4: r.append((st,i-1))
            st=None
    if st is not None: r.append((st,len(row)-1))
    return r
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.array([202,202,202])
    m=np.abs(im-bg).sum(2)>30
    t,b=tops[k];H=b-t
    print('==',k,'H',H)
    for fr in [0.30,0.36,0.40,0.42,0.44,0.46,0.48,0.50,0.52,0.55,0.60,0.65,0.69,0.72,0.78,0.85,0.92,0.96]:
        y=int(t+fr*H)
        rr=runs(m[y])
        print(f'{fr:.2f} y{y}', [(a,b_, round((b_-a)/H*1000)) for a,b_ in rr])
