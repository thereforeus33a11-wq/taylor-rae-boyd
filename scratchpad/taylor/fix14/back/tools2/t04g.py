# t04g: bare left-wrist band tip (rows 1064-1100) re-rendered with a clean taper; clothed right cuff band bulge removed.
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from scipy.signal import savgol_filter
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04f.png'); C=L(D+'/stages2/C_t04f.png')
INK=np.array([20,11,14.])
o=B.copy(); l=lum(B)
ys=np.arange(1064,1102); es=[]
for y in ys:
    xs=[x for x in range(484,508) if l[y,x]<70]
    a=xs[0]; p=l[y,a-1]; cov=np.clip((190-p)/(190-20),0,1)
    es.append(a-cov)
es=np.array(es); esm=savgol_filter(es,9,2)
prof=np.array([(207,229,242),(190,205,219),(176,186,200),(173,180,194)],float)
for k,y in enumerate(ys):
    e=esm[k]
    t=np.clip((1098-y)/(1098-1086),0,1); bw=3.0*(t*t*(3-2*t)) if y>1086 else 3.0
    sk=o[y,int(np.floor(e-bw))-4]
    for x in range(int(np.floor(e-bw))-1,int(np.floor(e))+1):
        col=np.zeros(3)
        for sx in x+(np.arange(4)+0.5)/4:
            if sx>=e: col+=INK
            elif sx>=e-bw: d=(e-sx)/max(bw,1e-3)*(len(prof)-1); i0=int(d); i1=min(i0+1,len(prof)-1); col+=prof[i0]*(1-(d-i0))+prof[i1]*(d-i0)
            else: col+=sk
        o[y,x]=col/4
# clothed cuff bulge: band pixels left of the bare band edge under the right cuff -> the bare's pixels
c2=C.copy(); n=0
inkC=(lum(C)<70)|((C[...,0]-C[...,1])>90)
nearink=cv2.dilate(inkC.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
for y in range(588,606):
    for x in range(1050,1066):
        if nearink[y,x]: continue
        if np.abs(C[y,x]-B[y,x]).max()>6: c2[y,x]=B[y,x]; n+=1
# AA pixels at the old bulge edge next to the cuff outline: swap the band component for the bare skin
BAND=np.array([190,205,220.])
for y in range(586,600):
    for x in range(1050,1062):
        p=C[y,x]
        if inkC[y,x] or not nearink[y,x]: continue
        if p[2]>p[0]-12 and p.mean()>70 and not (B[y,x,2]>B[y,x,0]-12):
            a=np.clip((BAND.mean()-p.mean())/(BAND.mean()-20),0,1)
            c2[y,x]=a*np.array([20,11,14.])+(1-a)*B[y,x]; n+=1
print('cuff bulge px',n)
S(o,D+'/stages2/B_t04g.png'); S(c2,D+'/stages2/C_t04g.png')
