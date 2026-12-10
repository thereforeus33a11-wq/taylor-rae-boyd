"""master clothed: the cast shadow under the visor on the front hair was a flat block with a straight, hard edge;
same treatment as her-right's lock (curved AA edge, mirrored curve)"""
from common import *
from visor_shadow import soften
im=load('w/m24_c.png').astype(np.float32)
ye_hr=lambda x: 230.0+2.4*np.sin(np.pi*(x-933)/26.0)+0.6*np.sin(x*1.3)
out=soften(im,range(711,733),212,(222,238),lambda x: ye_hr(1663-x),w=0.9,dbg=False)
save(out,'w/m25_c.png')
