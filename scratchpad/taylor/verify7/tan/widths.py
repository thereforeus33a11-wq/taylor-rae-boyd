import sys, numpy as np
d=np.load(sys.argv[1]); x0,y0=int(sys.argv[2]),int(sys.argv[3])
boxes=sys.argv[4:]
for bx in boxes:
    a,b,c,e=map(int,bx.split(','))
    sub=d[b-y0:e-y0, a-x0:c-x0]
    # per-column ridge width
    cols=[]
    for i in range(0,sub.shape[1],max(1,sub.shape[1]//10)):
        col=sub[:,i]
        if col.max()>0: cols.append((a+i, round(2*col.max(),1), b+int(col.argmax())))
    print(bx, cols)
