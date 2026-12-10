import numpy as np, sys
d=np.load(sys.argv[1]); Y0,X0=490,600
for x in (690,700,709,720,735,750):
    col=d[:,x-X0]; ys=np.arange(Y0,Y0+len(col))
    k=np.nonzero((np.abs(col)>=3)&(ys>500))[0]
    print('x',x,'first |dY|>=3 at y',ys[k[0]] if len(k) else None, 'dY rows 525-545:', np.round(col[525-Y0:546-Y0:2],1).tolist())
