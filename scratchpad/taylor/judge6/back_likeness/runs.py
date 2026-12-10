import numpy as np, sys
for k in ['front','s0','s1','s10','q0']:
    m = np.load(k+'_mask.npy')
    h,w = m.shape
    print('==',k)
    step = int(h/60)
    for y in range(0,h,step):
        r = m[y].astype(int)
        dif = np.diff(np.concatenate([[0],r,[0]]))
        st = np.where(dif==1)[0]; en = np.where(dif==-1)[0]
        runs = [(a,b-a) for a,b in zip(st,en) if b-a>3]
        if runs: print(y, runs)
