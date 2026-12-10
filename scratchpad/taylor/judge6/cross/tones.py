import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
# skin-like pixel median over the leg region y range, hair median, denim median
for k,f in files.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    h=a.shape[0]
    reg=a[int(h*0.55):int(h*0.85)].reshape(-1,3)
    r,g,b=reg.T
    skin=reg[(r>150)&(r-b>50)&(r-g>25)&(g>80)]
    reg2=a[int(h*0.42):int(h*0.50)].reshape(-1,3); r,g,b=reg2.T
    den=reg2[(b>r+15)&(b<200)&(r<140)]
    reg3=a[int(h*0.05):int(h*0.35)].reshape(-1,3); r,g,b=reg3.T
    hair=reg3[(r>200)&(g>180)&(b>120)&(r-b>30)&(r-b<90)]
    print(k,'skin med',np.median(skin,0).astype(int),'p25',np.percentile(skin,25,0).astype(int),'p75',np.percentile(skin,75,0).astype(int),'denim',np.median(den,0).astype(int) if len(den) else None,'hair',np.median(hair,0).astype(int))
