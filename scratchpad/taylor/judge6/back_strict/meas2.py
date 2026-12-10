import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    h,w,_=im.shape
    s=im.sum(2)
    ink=s<250
    rows=np.where(ink.sum(1)>=2)[0]
    print(k,'ink top',rows[0],'ink bot',rows[-1])
    # hair colored rows: pale yellow (r>200,g>180,b<190, r-b>30)
    r,g,b=im[...,0],im[...,1],im[...,2]
    hair=(r>200)&(g>180)&(r-b>35)&(r-g<40)
    hr=np.where(hair.sum(1)>5)[0]
    print('   hair rows',hr[0],hr[-1])
