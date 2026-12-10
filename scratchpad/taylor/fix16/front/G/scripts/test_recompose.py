import os, sys, time
import numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/F/scripts')
from common import *
import clothed, render
t=time.time()
bare=load(os.path.join(BDIR,'bare_v16face.png'))
cr=load(os.path.join(WORK,'clothed_render_v16face.png'))
comp,info=clothed.compose(bare,cr)
v14c=load(V14C); M=mask()
img=v14c.copy(); img[M]=comp[M]
img=np.clip(np.round(img),0,255)
cur=load(os.path.join(BDIR,'clothed_v16face.png'))
d=np.abs(img-cur).max(-1)
print('diff px >0:',(d>0).sum(),' >2:',(d>2).sum(), 'max',d.max(), time.time()-t)
img2,nh=render.dehalo(img,v14c,M)
d=np.abs(np.clip(np.round(img2),0,255)-cur).max(-1)
print('after dehalo diff px >0:',(d>0).sum(),' >2:',(d>2).sum(), 'max',d.max(), nh)
from scipy import ndimage as ndi
dd=np.abs(img-cur).max(-1)>2
lab,n=ndi.label(ndi.binary_dilation(dd,iterations=3))
for s in ndi.find_objects(lab): print(s, dd[s].sum())
