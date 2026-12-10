# t04d (bare): skin-side anti-aliasing for the two hair-edge lines (her-left 686-716,440-575; her-right 968-1006,440-600)
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from edgefix import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04c.png'); C=L(D+'/stages2/C_t04c.png')
INK=np.array([20,11,14.])
o=B.copy(); l=lum(B)
def fix_line(y0,y1,xg0,xg1,skin_left):
    global o
    ys=np.arange(y0,y1); es=[]
    for y in ys:
        xs=np.nonzero(l[y,xg0:xg1]<70)[0]+xg0
        if len(xs) and len(es) and not np.isnan(es[-1]): xs=xs[np.abs(xs-es[-1])<8]
        elif len(xs) and not skin_left: xs=xs[xs<995]
        if len(xs)==0: es.append(np.nan); continue
        if skin_left:
            a=xs.min(); f=np.clip((l[y,a-1]-l[y,a-2])/(20-l[y,a-2]+1e-3),0,1) if False else 0
            # edge = left boundary of the ink run, plus any partial pixel on the skin side
            pl=l[y,a-1]; sk=l[y,a-3]; cov=np.clip((sk-pl)/(sk-20),0,1)
            es.append(a-cov)
        else:
            b=xs.max(); pr=l[y,b+1]; sk=l[y,b+3]; cov=np.clip((sk-pr)/(sk-20),0,1)
            es.append(b+1+cov)
    es=np.array(es); ok=~np.isnan(es)
    es[~ok]=np.interp(ys[~ok],ys[ok],es[ok])
    from scipy.signal import savgol_filter
    sm=savgol_filter(es,15,2)
    for k,y in enumerate(ys):
        e=sm[k]
        for x in range(int(np.floor(e))-2,int(np.floor(e))+3):
            if skin_left:
                cov=np.clip(x+1-e,0,1); sk=o[y,int(np.floor(min(e,es[k])))-3]
            else:
                cov=np.clip(e-x,0,1); sk=o[y,int(np.ceil(max(e,es[k])))+3]
            if cov>=0.999:
                if l[y,x]<70: continue
                o[y,x]=INK; continue
            o[y,x]=cov*INK+(1-cov)*sk
    return es,sm
e1,s1=fix_line(448,574,676,722,True)
e2,s2=fix_line(448,600,962,1012,False)
print('max |raw-smooth| L %.2f R %.2f'%(np.abs(e1-s1).max(),np.abs(e2-s2).max()))
S(o,D+'/stages2/B_t04d.png'); S(C,D+'/stages2/C_t04d.png')
