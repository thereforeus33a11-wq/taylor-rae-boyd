import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.array([202,202,202])
    m=np.abs(im-bg).sum(2)>30
    t,b=tops[k];H=b-t
    # gap between legs: at y = t+0.62H find the two leg runs and middle
    y=int(t+0.62*H)
    xs=np.where(m[y])[0]
    # find largest gap in central part
    cen=[x for x in xs]
    gaps=[(xs[i+1]-xs[i],xs[i],xs[i+1]) for i in range(len(xs)-1)]
    g=max(gaps)
    midx=(g[1]+g[2])//2
    # go upward along midx until foreground
    yy=y
    while not m[yy,midx]: yy-=1
    crotch=yy
    print(k,'H',H,'mid x',midx,'crotch y',crotch,'frac',round((crotch-t)/H,3),'crotch->sole frac',round((b-crotch)/H,3))
