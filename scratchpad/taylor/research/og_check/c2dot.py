import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np
from dotsz import dotstats
hexs=lambda v:'#%02X%02X%02X'%tuple(int(round(x)) for x in v)
for n,f,box,kw in [('page p1','9a2d88df-image.jpg',(450,1775,850,1880),dict(bgsize=31,sep=5,win=20)),
                   ('closeup dbcb6747','dbcb6747-image.png',(292,116,551,184),dict(bgsize=21,sep=4,win=14))]:
    d,A=dotstats(f,box,**kw)
    core=np.array([o['core'] for o in d]); bg=np.array([o['bg'] for o in d])
    print(n,'n',len(d),'core median',hexs(np.median(core,0)),'bg median',hexs(np.median(bg,0)),'core/bg',np.round(np.median(core/bg,0),2))
