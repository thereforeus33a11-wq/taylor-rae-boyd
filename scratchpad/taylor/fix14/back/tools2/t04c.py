# t04c: her-left waist outline (rows 846-906) thinned from the background side to the weight of her-right waist outline.
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from scipy.signal import savgol_filter
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04b.png'); C=L(D+'/stages2/C_t04b.png')
BGc=np.array([203,202,202.])
def rows_info(img,y0,y1,x0,x1):
    l=lum(img); info=[]
    for y in range(y0,y1):
        d=np.clip((185-l[y,x0:x1])/(185-20),0,1)
        i=int(np.argmax(d>0.5)); 
        j=i
        while j<len(d) and d[j]>0.5: j+=1
        # outer edge: walk left from i while partial
        k=i
        while k>0 and d[k-1]>0.03: k-=1
        a=x0+k+(1-d[k]) if k<i else x0+i+(1-d[i])
        a=x0+i-d[k:i].sum()+(1-d[i]) if k<i else a
        m=j
        while m<len(d) and d[m]>0.03: m+=1
        b=x0+j+d[j:m].sum()
        info.append((y,a,b,x0+i,x0+j))
    return np.array(info)
def thin(img,y0,y1,target):
    out=img.copy(); inf=rows_info(img,y0,y1,640,720)
    cx=0.5*(inf[:,1]+inf[:,2]); slope=np.gradient(savgol_filter(cx,9,2))
    kfac=np.sqrt(1+slope**2)         # horizontal width = perp width * kfac
    h=inf[:,2]-inf[:,1]; perp=h/kfac
    hs=savgol_filter(perp,9,2)
    for n,(y,a,b,i0,j0) in enumerate(inf):
        y=int(y); tw=target(y)
        if hs[n]<=tw: continue
        dh=(hs[n]-tw)*kfac[n]
        a2=a+dh
        ink=img[y,int(i0):int(j0)].min(0) if j0>i0 else np.array([20,11,14.])
        for x in range(int(np.floor(a))-1,int(np.floor(a2))+2):
            cov=np.clip(x+1-a2,0,1)
            if cov>=1 and img[y,x].mean()<60: continue
            out[y,x]=cov*ink+(1-cov)*BGc if cov<1 else img[y,x]
    return out,perp,hs
def target(y):
    t=1.0
    if y<852: t=np.clip((y-846)/6,0,1)
    if y>898: t=np.clip((906-y)/8,0,1)
    return 2.85*t+9*(1-t)
B6,p,hs=thin(B,846,906,target); C6,_,_=thin(C,846,906,target)
print('perp before',np.round(hs[::6],2))
S(B6,D+'/stages2/B_t04c.png'); S(C6,D+'/stages2/C_t04c.png')
