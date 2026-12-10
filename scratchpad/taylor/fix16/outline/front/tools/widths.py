import numpy as np
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
def runs(row_ink):
    # return list of (start,end) runs of True
    d=np.diff(np.r_[0,row_ink.astype(int),0])
    s=np.nonzero(d==1)[0]; e=np.nonzero(d==-1)[0]
    return list(zip(s,e))
def cov(px):
    # ink coverage: 1 for black, partial for antialiased: use (200-lum)/190 clipped vs bg; approximate
    return px
for name in ['clothed','bare']:
    a=np.array(Image.open(B+name+'_v14.png').convert('RGB')).astype(float)
    lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    bgish=(np.abs(a-200).max(2)<=12)
    print('==',name)
    # for each row, scan from left: first non-bg pixel; then measure ink 'mass' = sum over next 12 px of clip((L_bg - lum)/(L_bg-10),0,1) until band/skin reached
    prevL=prevR=None
    out=[]
    for y in range(1150,2330):
        xs=np.nonzero(~bgish[y,400:1250])[0]
        if len(xs)==0: continue
        xl=400+xs[0]; xr=400+xs[-1]
        def mass(x0,step):
            m=0; x=x0
            for k in range(14):
                L=lum[y,x]
                if L<60: m+=1
                elif L<150: m+=(150-L)/90.0
                else:
                    if k>2: break
                x+=step
            return m
        wl=mass(xl,1); wr=mass(xr,-1)
        out.append((y,xl,wl,xr,wr))
    out=np.array(out)
    # report jumps
    for col,lab in ((2,'L'),(4,'R')):
        w=out[:,col]
        # smooth baseline
        from scipy.ndimage import median_filter
        med=median_filter(w,size=31)
        dev=w-med
        idx=np.nonzero(np.abs(dev)>1.2)[0]
        # group
        groups=[]
        for i in idx:
            if groups and i-groups[-1][-1]<=3: groups[-1].append(i)
            else: groups.append([i])
        print(lab,'width stats: mean %.2f'%w.mean(),'p10 %.2f p90 %.2f'%(np.percentile(w,10),np.percentile(w,90)))
        for g in groups:
            ys=out[g,0]; xs=out[g,col-1]
            print('  y%d-%d x~%d  w=%s med=%.1f'%(ys.min(),ys.max(),xs.mean(),np.round(out[g,col],1).tolist()[:6],med[g].mean()))
    np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/front/tools/%s_rowwidths.npy'%name,out)
