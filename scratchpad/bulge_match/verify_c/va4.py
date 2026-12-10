import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
lum=lambda a:a@np.array([0.299,0.587,0.114])
ims={'hl':A(R+'fly_closed/final/clothed_hisleft.png'),'hrn':A(R+'bulge_match/final/clothed_hisright.png',True),'hro':A(R+'fly_closed/final/clothed_hisright.png',True)}
def fb(a,y):
    l=lum(a[y]); bg=np.median(np.r_[l[200:400],l[1300:1500]])
    fig=(np.abs(l-bg)>20)|((a[y].max(1)-a[y].min(1))>30)
    f=next(x for x in range(300,1400) if fig[x:x+4].all())
    b=next(x for x in range(1400,300,-1) if fig[x-3:x+1].all())
    # subpixel
    def sp(x,step):
        t=0.5*(bg+np.median(l[x+2*step:x+8*step:step] if step>0 else l[x+8*step:x+2*step][::-1]))
        for q in range(x-4*step,x+5*step,step):
            if (l[q]-t)*(l[q+step]-t)<=0 and l[q]!=l[q+step]: return q+step*(t-l[q])/(l[q+step]-l[q])
        return float(x)
    return sp(f,1), sp(b,-1)
print('body back edge (mirrored) and front edge per row: hl+2 vs hrn')
for y in (949,956,1100,1150,1183,1200,1215,1226,1250,1300,1326,1350,1378,1391,1420,1450,1462,1465):
    f0,b0=fb(ims['hl'],y); f1,b1=fb(ims['hrn'],y)
    print(y,'hl+2 front %.1f back %.1f | hrn front %.1f back %.1f | back diff %.1f front diff %.1f'%(f0+2,b0+2,f1,b1,b1-b0-2,f1-f0-2))
# landmarks (hl coords from ARM targets, +2 for hrn); relations
pts={'cuff_mid':(897.5,1226),'thumb_tip':(809,1391),'lowest_tip':(903,1465),'elbow':(914.7,956)}
for k,(x,y) in pts.items():
    f0,b0=fb(ims['hl'],y); f1,b1=fb(ims['hrn'],y)
    print(k,'hl: back-x %.1f x-front %.1f | hrn: back-x %.1f x-front %.1f | delta back-x %.1f, x-front %.1f'%(b0-x,x-f0,b1-(x+2),(x+2)-f1,(b1-(x+2))-(b0-x),((x+2)-f1)-(x-f0)))
# butt back-most and crease
for nm in ('hl','hrn'):
    ys=np.arange(1100,1450); bk=np.array([fb(ims[nm],y)[1] for y in ys])
    i=int(np.argmax(bk)); s=ndi.gaussian_filter1d(bk,3); c=np.gradient(np.gradient(s))
    w=(ys>ys[i]+40)&(ys<ys[i]+180); j=np.argmin(np.where(w,c,9)); 
    print(nm,'butt back-most row %d x %.1f; crease (max concave) row %d x %.1f'%(ys[i],bk[i],ys[j],bk[j]))
