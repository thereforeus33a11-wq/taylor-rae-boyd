import numpy as np
def runs(r):
    dif = np.diff(np.concatenate([[0],r.astype(int),[0]]))
    st = np.where(dif==1)[0]; en = np.where(dif==-1)[0]
    return [(a,b) for a,b in zip(st,en) if b-a>3]
for k in ['front','s0','s1','s10','q0']:
    m = np.load(k+'_mask.npy'); h,w = m.shape
    ys = np.where(m.any(1))[0]
    sole = ys[-1]
    # crown: first row with a run wider than 0.07*h
    crown = next(y for y in range(h) if any(b-a>0.07*h for a,b in runs(m[y])))
    H = sole-crown
    # center x: median of mask x over the legs region
    print('==',k,'crown',crown,'sole',sole,'H',H)
    # print central runs from 0.40H to 0.56H every 0.005H
    cx = None
    for f in np.arange(0.40,1.0,0.01):
        y = int(crown+f*H)
        rs = runs(m[y])
        print(f'{f:.2f} y{y}', [(int(a),int(b),int(b-a)) for a,b in rs])
