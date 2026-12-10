import numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review14/back_linework_r1')
from lw import *
from scipy.ndimage import median_filter
p=sys.argv[1]
A=load(p); res=edges(A); T=tracks(res)
for t in T:
    P=np.array(t['pts'],float); ys,xs,ws=P[:,0],P[:,1],P[:,2]
    n=len(P); wn=np.full(n,np.nan)
    for i in range(n):
        a=max(0,i-4); b=min(n-1,i+4)
        s=(xs[b]-xs[a])/(ys[b]-ys[a]) if b>a else 0
        if abs(s)<=1.2: wn[i]=ws[i]/np.sqrt(1+s*s)
    ok=~np.isnan(wn)
    if ok.sum()<10: continue
    wf=wn.copy(); wf[~ok]=np.nanmedian(wn)
    med=median_filter(wf,size=31,mode='nearest')
    dev=wf-med
    flags=[]
    i=0
    while i<n:
        if ok[i] and abs(dev[i])>1.0:
            j=i
            while j<n and ok[j] and abs(dev[j])>0.7: j+=1
            if j-i>=2: flags.append((int(ys[i]),int(ys[j-1]),int(xs[i]),int(xs[j-1]),round(float(np.mean(dev[i:j])),2),round(float(np.mean(med[i:j])),2)))
            i=j+1
        else: i+=1
    # thick runs
    thick=[]
    i=0
    while i<n:
        if ok[i] and wf[i]>4.6:
            j=i
            while j<n and ok[j] and wf[j]>4.2: j+=1
            if j-i>=6: thick.append((int(ys[i]),int(ys[j-1]),int(xs[i]),int(xs[j-1]),round(float(np.mean(wf[i:j])),2)))
            i=j+1
        else: i+=1
    if flags or thick:
        print(t['s'],'track y',int(ys[0]),int(ys[-1]))
        for f in flags: print('   dev',f)
        for f in thick: print('   THICK',f)
