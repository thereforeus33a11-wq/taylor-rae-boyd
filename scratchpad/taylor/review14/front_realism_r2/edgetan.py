from PIL import Image
import numpy as np,sys
f=sys.argv[1]; side=sys.argv[2]
a=np.asarray(Image.open(f).convert('RGB')).astype(float)
bg=a[5,5]; d=np.abs(a-bg).sum(2)
for y in range(900,1260,8):
    row=d[y]
    xs=np.where(row>30)[0]
    # find body edge: for left side, skip arm segments: take segment containing body (choose x between 540 and 700)
    # walk inward from 'start' until skin found 12px inside the outline
    if side=='L':
        cand=[x for x in range(540,720) if row[x]>30]
        if not cand: continue
        x0=cand[0]; xin=x0+14
    else:
        cand=[x for x in range(1100,900,-1) if row[x]>30]
        if not cand: continue
        x0=cand[0]; xin=x0-14
    p=a[y,xin]; gr=p[1]/max(p[0],1)
    print(y, x0, xin, tuple(int(v) for v in p), 'PALE' if gr>0.775 else ('tan' if p[0]>p[2]+30 else 'other'))
