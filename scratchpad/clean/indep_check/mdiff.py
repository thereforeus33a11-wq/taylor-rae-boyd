from load import *
from scipy import ndimage as nd
EYE=[(962,305,1067,369),(873,320,928,369)]; MOUTH=[(897,409,1007,471)]
def inside(m,boxes,sc):
    a=np.zeros(m.shape,bool)
    for x0,y0,x1,y1 in boxes: a[y0*sc:y1*sc,x0*sc:x1*sc]=True
    return a
for name,ld,sc in [('2x',m2,2),('1x',m1,1)]:
    M={v:ld(v) for v in V}
    for a,b,boxes in [('E1_MA','E1_MB',MOUTH),('E2_MA','E2_MB',MOUTH),('E1_MA','E2_MA',EYE),('E1_MB','E2_MB',EYE),('E1_MA','E2_MB',EYE+MOUTH)]:
        d=np.abs(M[a]-M[b]).max(2)
        allowed=inside(d,boxes,sc)
        out=(d>0)&~allowed
        ys,xs=np.nonzero(out)
        bbx=(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None
        print(name,a,b,'diff px',int((d>0).sum()),'outside boxes',int(out.sum()),'max outside',int(d[out].max()) if out.any() else 0,'bbox',bbx)
        if out.any():
            lab,n=nd.label(nd.binary_dilation(out,iterations=4))
            for s in nd.find_objects(lab)[:10]:
                print('   comp',(s[1].start,s[0].start,s[1].stop,s[0].stop),int(out[s].sum()),int(d[s][out[s]].max()))
