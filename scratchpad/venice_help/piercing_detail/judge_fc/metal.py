import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ims={k:np.asarray(Image.open(p).convert('RGB')).astype(float) for k,p in [('canon','../him/him_front_Apose.png'),('paint','paint/front_detailed.png'),('model','model/front_detailed.png')]}
def sat(a):
    mx=a.max(2); mn=a.min(2); return (mx-mn)/(mx+1e-3)
# metal = low saturation (grey/black/white) on pink skin
def metal_mask(a,box,ref):
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1]
    S=sat(s); 
    m=(S<0.16)|(s.mean(2)<70)
    return m
boxes={'1 septum':(814,412,862,454),'6 midhelix':(978,370,1014,404),'8 rim':(676,398,708,428),'7 lobeL':(945,404,979,450),'9 lobeR':(715,426,751,470),'10 navel':(790,950,890,1020)}
for name,b in boxes.items():
    print('==',name)
    for k,a in ims.items():
        m=metal_mask(a,b,None)
        if name in ('6 midhelix','8 rim','7 lobeL','9 lobeR'):
            # background grey is also low-sat: restrict to pixels differing from bg grey (178,175,175) by luma
            s=a[b[1]:b[3],b[0]:b[2]]; L=s.mean(2)
            m=m&((L<140)|(L>205))
        lab,n=ndi.label(m)
        sizes=np.bincount(lab.ravel()); sizes[0]=0; l=sizes.argmax(); mm=lab==l
        ys,xs=np.nonzero(mm)
        print(f'  {k:6s} area {mm.sum():4d} bbox x {xs.min()+b[0]}-{xs.max()+b[0]} y {ys.min()+b[1]}-{ys.max()+b[1]}  ({xs.max()-xs.min()+1}x{ys.max()-ys.min()+1})')
        if name=='1 septum':
            for side,xr in [('left',(0,24)),('right',(24,48))]:
                sel=mm[:,xr[0]:xr[1]]; yy=np.nonzero(sel.any(1))[0]
                print(f'      {side} arm top y {yy.min()+b[1]}')
            # tube thickness: for rows 428-436, width of runs
            for y in (428,432,436):
                row=mm[y-b[1]]; runs=[];x=0
                while x<len(row):
                    if row[x]:
                        s0=x
                        while x<len(row) and row[x]: x+=1
                        runs.append((s0+b[0],x-s0))
                    else: x+=1
                print('      y',y,'runs',runs)
