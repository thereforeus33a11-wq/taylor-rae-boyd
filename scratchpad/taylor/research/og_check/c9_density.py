import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from scipy import ndimage as ndi
from fk import detect, load
f='9a2d88df-image.jpg'
im=load(f)
for name,box in [('L',(300,1700,1000,2250)),('R',(1000,1850,1600,2300))]:
    dots,info=detect(f,box)
    x0,y0,x1,y1=box; c=im[y0:y1,x0:x1]; R,G,B=c[...,0],c[...,1],c[...,2]
    grm=ndi.median_filter(G/np.maximum(R,1),size=15)
    skin=info['skin']
    denim=ndi.binary_opening(B>R+5,structure=np.ones((3,3)))
    pale=skin&(grm>0.762); tan=skin&(grm<0.745)
    pale=ndi.binary_opening(pale,structure=np.ones((7,7)))
    tan=ndi.binary_opening(tan,structure=np.ones((7,7)))
    # keep pale components touching (within 12px of) denim = crescents
    lab,n=ndi.label(pale); near=ndi.binary_dilation(denim,iterations=12)
    keep=np.zeros_like(pale)
    for i in range(1,n+1):
        m=lab==i
        if (m&near).sum()>200 and m.sum()>3000: keep|=m
    pale=keep
    dp=ndi.distance_transform_edt(~pale); dtan=ndi.distance_transform_edt(~tan)
    signed=np.where(pale,-dtan,dp)  # negative inside pale, measured to tan; positive in tan, measured to pale
    hemd=ndi.distance_transform_edt(~denim)
    valid=skin&(pale|tan)&(hemd<400)
    # coverage map: freckle pixels
    fm=np.zeros(pale.shape,bool)
    lab2=info['lab']
    ids=set()
    for d in dots:
        yy=int(round(d['y']))-y0; xx=int(round(d['x']))-x0
    # recompute membership: pixels of accepted components
    acc=np.zeros(lab2.max()+1,bool)
    for d in dots:
        yy=int(round(d['y']))-y0; xx=int(round(d['x']))-x0
        # find label nearest to centroid
        l=lab2[yy,xx]
        if l==0:
            win=lab2[max(0,yy-3):yy+4,max(0,xx-3):xx+4]; l=win.max()
        acc[l]=True
    fm=acc[lab2]&(lab2>0)
    print('==',name,'dots',len(dots))
    bins=[(-400,-60),(-60,-40),(-40,-20),(-20,0),(0,20),(20,40),(40,60),(60,80),(80,100),(100,150),(150,250)]
    for a,b in bins:
        m=valid&(signed>=a)&(signed<b)
        if m.sum()<500: print(' %5d..%4d  n/a'%(a,b)); continue
        cov=fm[m].mean()*100
        # dots per 50x50 via centroids
        cnt=0
        for d in dots:
            yy=int(round(d['y']))-y0; xx=int(round(d['x']))-x0
            if m[yy,xx]: cnt+=1
        print(' %5d..%4d  area %6d px  coverage %5.1f%%  dots/2500px2 %5.2f'%(a,b,m.sum(),cov,cnt/m.sum()*2500))
    json.dump(dots,open('dots_p1_%s.json'%name,'w'))
    np.save('signed_p1_%s.npy'%name,signed); np.save('valid_p1_%s.npy'%name,valid); np.save('hemd_p1_%s.npy'%name,hemd)
