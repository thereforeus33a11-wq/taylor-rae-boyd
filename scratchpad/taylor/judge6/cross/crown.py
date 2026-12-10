import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
res={}
for k,f in files.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(a[:20,:20].reshape(-1,3),axis=0)
    m=np.abs(a-bg).sum(2)>40
    w=m.sum(1)
    # crown: first row where width>=90
    crown=int(np.argmax(w>=90))
    rows=np.where(w>2)[0]; ground=int(rows.max())
    res[k]=(crown,ground)
    print(k,'crown',crown,'ground',ground,'H',ground-crown)
