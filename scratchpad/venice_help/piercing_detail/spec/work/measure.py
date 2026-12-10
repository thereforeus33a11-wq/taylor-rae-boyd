import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im=np.asarray(Image.open('him/him_front_Apose.png').convert('RGB')).astype(float)
L=0.299*im[...,0]+0.587*im[...,1]+0.114*im[...,2]
def hx(c): return '#%02X%02X%02X'%tuple(int(round(v)) for v in c)
items={
 '1 septum':((818,418,858,448),110),
 '2a brow top':((913,304,929,319),95),
 '2b brow bottom':((913,319,929,334),95),
 '3 vamp his R':((815,463,833,481),95),
 '4 vamp his L':((849,461,866,478),95),
 '5 upper helix ball':((994,353,1010,369),95),
 '6 mid helix hoop':((985,376,1008,398),120),
 '7 lobe hoop his L':((950,410,972,444),120),
 '8 rim hoop his R':((683,403,702,423),120),
 '9 lobe hoop his R':((721,432,745,461),120),
 '10a navel skull':((817,960,856,1010),200),
 '10b navel ball his R':((800,974,818,993),200),
 '10c navel ball his L':((860,975,880,995),200),
}
for k,((x0,y0,x1,y1),th) in items.items():
    sub=im[y0:y1,x0:x1]; l=L[y0:y1,x0:x1]
    if k.startswith('10'):
        # metal = low saturation & differs from skin: skin is pinkish (r-b large)
        sat=sub.max(-1)-sub.min(-1)
        m=(sat<38)
    else:
        m=l<th
    lab,n=ndi.label(m)
    if n==0: print(k,'none'); continue
    sizes=ndi.sum(m,lab,range(1,n+1)); big=np.argmax(sizes)+1
    mm=ndi.binary_fill_holes(lab==big)
    ys,xs=np.nonzero(mm)
    cy,cx=ys.mean(),xs.mean()
    bw=xs.max()-xs.min()+1; bh=ys.max()-ys.min()+1
    vals=sub[mm]; lv=l[mm]
    order=np.argsort(lv)
    dark=vals[order[:max(1,len(order)//4)]].mean(0)
    med=np.median(vals,0)
    hi_i=np.argmax(lv); hy,hxp=ys[hi_i],xs[hi_i]
    top=vals[order[-max(1,len(order)//20):]].mean(0)
    print(f"{k:22s} bbox x{x0+xs.min()}-{x0+xs.max()} y{y0+ys.min()}-{y0+ys.max()}  size {bw}x{bh}  centroid ({x0+cx:.1f},{y0+cy:.1f}) area {mm.sum()}  med {hx(med)} dark25 {hx(dark)} top5 {hx(top)} maxL {lv.max():.0f} at d({hxp-cx:+.1f},{hy-cy:+.1f})")
