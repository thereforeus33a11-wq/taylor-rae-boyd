import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
tops={'front':(10,2414),'s0':(26,2436),'s1':(36,2406),'s10':(30,2427),'q0':(16,1962)}
bg=np.array([202,202,202])
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    m=np.abs(im-bg).sum(2)>30
    t,b=tops[k]
    for y in range(t,t+400):
        xs=np.where(m[y])[0]
        if len(xs)>0 and xs.max()-xs.min()>0.06*(b-t) and m[y,xs.min():xs.max()].mean()>0.7:
            print(k,'crown y',y,'width',xs.max()-xs.min(),'crown->sole',b-y); break
