import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/bulge_match/final/'
def A(v): return np.asarray(Image.open(R+'clothed_%s.png'%v).convert('RGB')).astype(float)
def hand(a,xr,label):
    l=a@[0.299,0.587,0.114]; ch=a.max(2)-a.min(2)
    neut=(ch<=3)&(np.abs(a[...,2]-a[...,0])<=1.5)&(l<70)
    neut=ndi.binary_opening(neut,iterations=1)
    z=np.zeros_like(neut); z[950:1400,xr[0]:xr[1]]=1
    lab,n=ndi.label(neut&z); sz=ndi.sum(neut&z,lab,range(1,n+1)); g=lab==(1+np.argmax(sz))
    gy,gx=np.nonzero(g)
    skin=(a[...,0]>105)&(a[...,0]-a[...,1]>12)&(l>75)
    # cuff top: per glove column, topmost glove row where skin is directly above (within 3 px)
    tops=[]
    for x in range(gx.min(),gx.max()+1):
        col=np.nonzero(g[:,x])[0]
        if len(col)==0: continue
        t=col.min()
        if skin[t-4:t-1,x].any(): tops.append(t)
    # fingertips: skin + dark nails below glove: lowest non-background, non-denim px connected to fingers
    sk=skin.copy(); sk[g]=0; zz=np.zeros_like(sk); zz[gy.max()-60:gy.max()+150, gx.min()-40:gx.max()+40]=1
    lab2,n2=ndi.label(sk&zz); dG=ndi.distance_transform_edt(~g)
    fy=[]
    for k in range(1,n2+1):
        m=lab2==k
        if m.sum()<30 or dG[m].min()>5: continue
        fy.append(np.nonzero(m)[0].max())
    # nails: dark neutral px just below finger skin
    nl=neut&~ndi.binary_dilation(g,iterations=2)&ndi.binary_dilation(sk&zz&(dG<200),iterations=4)
    ny=np.nonzero(nl)[0]
    # elbow: blush centroid rows 820-1020 in arm region (skin with high R-G)
    red=a[...,0]-a[...,1]; zb=np.zeros_like(sk); zb[820:1030,xr[0]:xr[1]]=1
    s=np.clip(red-60,0,None)*(skin&zb)
    yy=np.arange(a.shape[0])[:,None]; cy=(s*yy).sum()/s.sum()
    print('%-22s glove rows %d-%d, cuff top (median over %d cols) %d, finger skin lowest %s, nail lowest %s, blush centroid row %.0f'%(label,gy.min(),gy.max(),len(tops),int(np.median(tops)) if tops else -1,max(fy) if fy else None,ny.max() if len(ny) else None,cy))
f=A('front'); b=A('back')
hand(f,(250,560),'front, image-left'); hand(f,(1100,1420),'front, image-right')
hand(b,(250,560),'back, image-left'); hand(b,(1100,1420),'back, image-right')
