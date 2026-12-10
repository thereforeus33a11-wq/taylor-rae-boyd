import sys
from PIL import Image
import numpy as np
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/'
def edges(f,y0,y1,side):
    a=np.array(Image.open(S+f+'.png').convert('L')).astype(float)
    out=[]
    for y in range(y0,y1):
        row=a[y]
        if side=='R':
            idx=np.where(row[600:1100]<60)[0]
            if not len(idx): out.append(np.nan); continue
            core=600+idx.max()
            seg=row[core:core+8]
            cov=np.clip((201-seg)/191,0,1).sum()
            out.append(core+cov)
        else:
            idx=np.where(row[550:1000]<60)[0]
            if not len(idx): out.append(np.nan); continue
            core=550+idx.min()
            seg=row[core-7:core+1]
            cov=np.clip((201-seg)/191,0,1).sum()
            out.append(core-cov)
    return np.array(out)
f1,f2,y0,y1,side=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
for f in (f1,f2):
    e=edges(f,y0,y1,side)
    k=9; pad=np.pad(e,(k//2,k//2),mode='edge')
    sm=np.convolve(pad,np.ones(k)/k,mode='valid')
    r=np.abs(e-sm)
    # report rows with residual > 0.6
    bad=np.where(r>0.22)[0]
    print(f, side, 'mean resid %.3f'%np.nanmean(r), 'rows>0.22:',len(bad))
    # cluster
    groups=[];
    for b in bad:
        if groups and b-groups[-1][-1]<=6: groups[-1].append(b)
        else: groups.append([b])
    for g in groups:
        print('   y %d-%d max %.2f x~%.0f'%(y0+g[0],y0+g[-1],r[g].max(),np.nanmean(e[g])))
