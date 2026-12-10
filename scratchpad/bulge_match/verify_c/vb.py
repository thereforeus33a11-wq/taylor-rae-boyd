import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def L(p,mir=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return a[:,::-1].copy() if mir else a
lum=lambda a: a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
hl0=L(R+'fly_closed/final/clothed_hisleft.png'); hl1=L(R+'bulge_match/final/clothed_hisleft.png')
hr0=L(R+'fly_closed/final/clothed_hisright.png',True); hr1=L(R+'bulge_match/final/clothed_hisright.png',True)
print('hr crotch area unchanged by arm fix:', bool((hr0[1100:1400,550:790]==hr1[1100:1400,550:790]).all()))

def edge_mid(a,y,x0=560,x1=760):
    """my method A: background = median of row x 480-560; walk from x0 until luma drops below bg-25 for 3 px;
    inside = median 4-10 px beyond; subpixel crossing of 50% level."""
    l=lum(a[y]); bg=np.median(l[470:560])
    xs=None
    for x in range(x0,x1):
        if (l[x:x+3] < bg-25).all(): xs=x; break
    if xs is None: return np.nan
    ins=np.median(l[xs+4:xs+10]); t=0.5*(bg+ins)
    for x in range(xs-5,xs+5):
        if (l[x]-t)*(l[x+1]-t)<=0 and l[x]!=l[x+1]:
            return x+(t-l[x])/(l[x+1]-l[x])
    return float(xs)
def edge_grad(a,y,x0=560,x1=760):
    """my method B: location of the steepest luma drop (bg -> outline) near the first dark run, parabola subpixel"""
    l=ndi.gaussian_filter1d(lum(a[y]),0.7); bg=np.median(l[470:560])
    xs=None
    for x in range(x0,x1):
        if (l[x:x+3] < bg-25).all(): xs=x; break
    if xs is None: return np.nan
    g=np.diff(l[xs-8:xs+6]); i=int(np.argmin(g))
    if 0<i<len(g)-1:
        d=(g[i-1]-g[i+1])/(2*(g[i-1]-2*g[i]+g[i+1]))
    else: d=0
    return xs-8+i+0.5+d
rows=np.arange(1140,1361)
res={}
for nm,a,sh in [('hl0',hl0,0),('hl1',hl1,0),('hrm',hr1,0)]:
    res[nm]={'A':np.array([edge_mid(a,y) for y in rows]),'B':np.array([edge_grad(a,y) for y in rows])}
np.savez('bulge_edges.npz',rows=rows,**{k+m:res[k][m] for k in res for m in 'AB'})
def at(arr,y): return arr[y-rows[0]]
for m in 'AB':
    hl=res['hl1'][m]; hr=res['hrm'][m]-5; h0=res['hl0'][m]
    sel=(rows>=1193)&(rows<=1290)
    d=hl[sel]-hr[sel]
    print(f'--- method {m}: |hl_new - (hr_m-5)| rows 1193-1290: max {np.nanmax(np.abs(d)):.2f} mean {np.nanmean(np.abs(d)):.2f}')
    for y in range(1180,1311,5): print(y, f'{at(h0,y):.1f} {at(hl,y):.1f} {at(hr,y):.1f} raw_hrm {at(res["hrm"][m],y):.1f}')
    for nm,arr,lab in [('hl1',hl,'hl new'),('hrm',res['hrm'][m],'hr mirrored'),('hl0',h0,'hl old')]:
        fly=np.nanmedian(arr[(rows>=1150)&(rows<=1190)])
        z=(rows>=1180)&(rows<=1340)
        i=np.nanargmin(np.where(z,arr,np.inf)); pk=rows[i]; px=arr[i]
        # run ahead of fly
        ahead=arr<fly
        j=i; 
        while j>0 and ahead[j-1]: j-=1
        k=i
        while k<len(rows)-1 and ahead[k+1]: k+=1
        n=(k-j+1) if ahead[i] else 0
        # swell top: first row >=1180 where arr < (median rows 1180-1190) - 0.5 continuously
        base=np.nanmedian(arr[(rows>=1180)&(rows<=1190)])
        top=None
        for yy in range(1185,1300):
            if all(at(arr,q) < base-0.3 for q in range(yy,yy+5)): top=yy; break
        # circle fit peak +-20
        sl=(rows>=pk-20)&(rows<=pk+20); yy=rows[sl].astype(float); xx=arr[sl]
        A=np.c_[2*xx,2*yy,np.ones_like(xx)]; b=xx**2+yy**2
        c=np.linalg.lstsq(A,b,rcond=None)[0]; r=np.sqrt(c[2]+c[0]**2+c[1]**2)
        # junction: max concave curvature after peak, within 30-80 rows after peak
        sm=ndi.gaussian_filter1d(np.nan_to_num(arr,nan=np.nanmean(arr)),2)
        cur=np.gradient(np.gradient(sm))
        win=(rows>pk+20)&(rows<pk+90)
        jn=rows[win][np.argmin(cur[win])]
        print(f'  {lab}: fly {fly:.1f} peak x {px:.1f} row {pk} protrusion {fly-px:.1f} rows ahead {n} ({rows[j]}-{rows[k]}) swell top {top} junction(min curv) {jn} circle r {r:.1f}')
