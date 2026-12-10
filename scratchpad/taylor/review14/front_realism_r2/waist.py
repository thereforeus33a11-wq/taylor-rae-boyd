from PIL import Image
import numpy as np,sys
b=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
c=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
for x in range(600,1001,20):
    gr=b[900:1100,x,1]/np.maximum(b[900:1100,x,0],1)
    # first row from top where pale (gr>0.775) for 3 consecutive rows, skipping ink
    yt=None
    for y in range(0,195):
        if all(gr[y+k]>0.775 and b[900+y+k,x].mean()>150 for k in range(3)): yt=900+y; break
    # clothed waistband top: first row from 950 with B>R (denim) or ink before denim
    yw=None
    for y in range(950,1100):
        p=c[y,x]
        if p[2]>p[0]+10: yw=y; break
    print(x, 'tanline',yt,'denim',yw, 'band', (yw-yt) if (yt and yw) else None)
