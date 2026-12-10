import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
f=sys.argv[1]; im=np.asarray(Image.open(D+f).convert('RGB')).astype(np.float32)
G=im[...,1]
# median filter to suppress freckles; measure along column the G channel step
Gm=ndi.median_filter(G,size=(1,9))
for spec in sys.argv[2:]:
    x,ya,yb=map(int,spec.split(','))
    col=Gm[ya:yb,x]
    hi=np.median(col[:8]); lo=np.median(col[-8:])
    t10=hi-0.1*(hi-lo); t90=hi-0.9*(hi-lo)
    i10=np.argmax(col<t10); i90=np.argmax(col<t90)
    print(f[:8],'x',x,'y',ya,yb,'G hi %.0f lo %.0f'%(hi,lo),'10-90 width (vertical) %d px'%(i90-i10),'at y',ya+i10, 'colors hi',im[ya+3,x].astype(int),'lo',im[yb-3,x].astype(int))
