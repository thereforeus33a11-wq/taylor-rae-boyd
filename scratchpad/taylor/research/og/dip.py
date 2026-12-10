import sys
sys.path.insert(0,'.')
from edge import profile, lum
import numpy as np
src=sys.argv[1]
for spec in sys.argv[2:]:
    x0,y0,x1,y1=map(int,spec.split(','))
    xs,ys,v=profile(src,x0,y0,x1,y1,7)
    L=lum(v); red=(v[:,0]-v[:,1])/np.maximum(v[:,0],1)
    # find edge = max change of red
    rs=np.convolve(red,np.ones(5)/5,mode='same'); d=np.diff(rs)
    j=5+np.argmax(np.abs(d[5:-5]))
    pre=L[max(0,j-30):j-8]; post=L[j+25:j+60]
    zone=L[j:j+25]
    print(spec,'edge at',(xs[j],ys[j]),'pale L %.0f'%pre.mean() if len(pre) else '', 'min L right after edge %.0f'%zone.min(), 'tan plateau L %.0f'%post.mean() if len(post) else '', 'dip=%.0f'%((post.mean()-zone.min()) if len(post) else 0),
          'pale', '#%02X%02X%02X'%tuple(v[max(0,j-30):j-8].mean(0).astype(int)) if len(pre) else '', 'dip col','#%02X%02X%02X'%tuple(v[j+np.argmin(zone)].astype(int)), 'tan','#%02X%02X%02X'%tuple(v[j+25:j+60].mean(0).astype(int)) if len(post) else '')
