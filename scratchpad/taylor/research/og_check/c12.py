import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np
from dotsz import dotstats, summarize
f='9a2d88df-image.jpg'
allp=[];allt=[]
for name,box in [('L',(300,1700,1000,2250)),('R',(1000,1850,1600,2300))]:
    signed=np.load('signed_p1_%s.npy'%name); valid=np.load('valid_p1_%s.npy'%name)
    reg=valid&(signed<100)
    dots,A=dotstats(f,box,region_mask=reg,tone=np.where(signed<0,0,1),win=20)
    pale=[o for o in dots if o['tone']==0]; tan=[o for o in dots if o['tone']==1]
    m=reg&A['valid']
    summarize('p1 crescent %s all'%name,dots,area_px=m.sum())
    summarize('p1 crescent %s pale'%name,pale,area_px=(m&(signed<0)).sum())
    summarize('p1 crescent %s tan'%name,tan)
    allp+=pale; allt+=tan
for nm,ds in (('pale',allp),('tan',allt)):
    core=np.array([o['core'] for o in ds]); bg=np.array([o['bg'] for o in ds])
    rat=core/bg
    hexs=lambda v:'#%02X%02X%02X'%tuple(int(round(x)) for x in v)
    print(nm,'core median',hexs(np.median(core,0)),'p10(dark)',hexs(np.percentile(core,10,0)),'bg median',hexs(np.median(bg,0)),'core/bg median',np.round(np.median(rat,0),2), 'darkest',hexs(core[np.argmin(core.sum(1))]))
    import pickle; pickle.dump(ds,open('c12_%s.pkl'%nm,'wb'))
