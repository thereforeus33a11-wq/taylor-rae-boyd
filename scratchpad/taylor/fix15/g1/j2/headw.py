import numpy as np
for v,crown in [('front',78),('back',77)]:
    m=np.load(v+'_mask.npy')
    out=[]
    for d in [10,20,40,60,80,100,130,160,200,250,300,350,400]:
        row=m[crown+d]
        xs=np.flatnonzero(row[500:1200])+500
        out.append((d,int(xs.min()),int(xs.max()),int(xs.max()-xs.min())))
    print(v,out)
