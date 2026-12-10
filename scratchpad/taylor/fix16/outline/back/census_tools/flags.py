import numpy as np
from PIL import Image
from scipy.ndimage import median_filter, uniform_filter1d
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools/'
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/'
BG=np.array([203,202,202])
for v in ['bare','clothed']:
    P=np.load(T+'prof_%s.npy'%v)
    cx,cy,sx,sy,dw,dcen,bwi,bwo,binr,dev,ny,nx=P.T
    a=np.asarray(Image.open(B+v+'_v14.png').convert('RGB')).astype(int)
    d=np.abs(a-BG).sum(2); m=d>18
    lab,n=ndi.label(m)
    for i in range(1,n+1):
        ys,xs=np.nonzero(lab==i)
        if len(ys)<50: print(v,'speck at',xs.mean(),ys.mean(),len(ys))
    N=len(dw)
    med=median_filter(dw,size=31,mode='wrap')
    # flag groups
    flags=[]
    def groups(mask,name,minlen=1):
        idx=np.nonzero(mask)[0]
        if len(idx)==0: return
        runs=np.split(idx,np.nonzero(np.diff(idx)>3)[0]+1)
        for r in runs:
            if len(r)>=minlen:
                flags.append((name,int(r[0]),int(r[-1]),int(cx[r].min()),int(cy[r].min()),int(cx[r].max()),int(cy[r].max()),float(dw[r].mean()),float(med[r].mean()),float(bwi[r].mean()),float(bwo[r].mean())))
    groups(dw<1.6,'thin/cut',2)
    groups(np.abs(dw-med)>1.6,'widthjump',2)
    groups(bwo>1.5,'band_outside',3)
    groups((bwi<1.0),'band_missing',6)
    groups(np.abs(dev)>0.9,'wobble',2)
    # band inner edge jaggedness
    binr2=np.where(np.isnan(binr),np.nan,binr)
    ok=~np.isnan(binr2)
    bm=median_filter(np.nan_to_num(binr2,nan=0),size=15,mode='wrap')
    groups(ok&(np.abs(binr2-bm)>1.5),'band_inner_jag',2)
    print(v,'N',N,'dark width median',np.median(dw[dw>0]),'p10',np.percentile(dw[dw>0],10),'p90',np.percentile(dw[dw>0],90))
    print(v,'band in median',np.median(bwi[bwi>0]))
    for f in flags:
        print(v,f[0],'arc',f[1],f[2],'box',f[3:7],'dw %.2f med %.2f bin %.1f bout %.1f'%f[7:])
