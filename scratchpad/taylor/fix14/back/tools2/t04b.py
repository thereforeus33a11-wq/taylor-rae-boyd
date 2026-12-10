# t04b: flecks: right-knee lilac streak (+ its band edge), forearm lilac pixels, clothed cuff-corner fleck. Same pixels in both images
import sys; sys.path.insert(0,sys.path[0])
from geo import *
from edgefix import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t04a.png'); C=L(D+'/stages2/C_t04a.png')
INK=np.array([20,11,14.])
def run(img):
    o=img.copy()
    # right knee streak: bluish pixels inside skin at x 1009-1013 -> inpaint from skin only
    m=np.zeros(o.shape[:2],np.uint8)
    for y in range(1694,1712):
        for x in range(1009,1013):
            p=o[y,x]
            if p[2]/max(p[0],1)>0.72: m[y,x]=1
    sub=np.clip(o[1680:1725,995:1025]+0.5,0,255).astype(np.uint8)
    mm=m[1680:1725,995:1025].copy()
    bandm=(sub[...,2].astype(int)>sub[...,0].astype(int)-20)
    f=cv2.inpaint(sub,(mm|bandm).astype(np.uint8),3,cv2.INPAINT_TELEA).astype(np.float32)
    blk=o[1680:1725,995:1025]; blk[mm>0]=f[mm>0]; o[1680:1725,995:1025]=blk
    # smooth the band edge there: skin (left) -> band (right)
    box=(1006,1020,1684,1720)
    p=measure(o,box,(236,177,155),(201,208,218),'row',+1)
    ps=smooth(p,med=5,win=21,poly=2)
    A=lambda t,q: o[t,int(np.floor(min(p[t-box[2]],ps[t-box[2]])))-3]
    Bc=lambda t,q: o[t,int(np.ceil(max(p[t-box[2]],ps[t-box[2]])))+2]
    o=apply(o,box,ps,A,Bc,'row',+1,span=(2,2))
    # forearm band tip (rows 794-818): rebuild ink-edge -> band -> skin per row (removes the lilac/pink dither)
    l=lum(o); es=[]; ys=list(range(794,819))
    for y in ys:
        xs=[x for x in range(1030,1046) if l[y,x]<60]
        xe=max(x for x in xs if x<1044)
        nxt=l[y,xe+1]; f=np.clip((185-nxt)/(185-10),0,1)
        es.append(xe+1+f)
    es=np.array(es); from scipy.signal import savgol_filter
    esm=savgol_filter(es,9,2)
    prof=np.array([(199,219,232),(186,200,213),(177,188,203),(174,185,200)],float)
    SK=np.array([182,110,86.])
    for k,y in enumerate(ys):
        e=esm[k]; t=np.clip((y-795)/(812-795),0,1); bw=3.6*(t*t*(3-2*t))**0.7
        x0=int(np.floor(e)); 
        for x in range(x0,x0+7):
            if l[y,x]<60 and x<e-0.5: continue
            sub=x+(np.arange(4)+0.5)/4; col=np.zeros(3)
            for sx in sub:
                if sx<e: col+=INK
                elif sx<e+bw: d=(sx-e)/max(bw,1e-3)*(len(prof)-1); i0=int(d); i1=min(i0+1,len(prof)-1); col+=prof[i0]*(1-(d-i0))+prof[i1]*(d-i0)
                else: col+=o[y,x+6] if x+6<1050 else SK
            o[y,x]=col/4
    return o
B5=run(B); C5=run(C)
# clothed cuff-corner fleck (596-606,1073-1081): a pale (240,197,167) hook under the hem corner -> the bare's band/skin there
pm=(np.abs(C5-np.array([240,197,167.])).max(2)<3); pm[:1070]=False; pm[1082:]=False; pm[:,:592]=False; pm[:,:]&=(np.arange(W)<616)[None,:]
for y,x in zip(*np.nonzero(pm)):
    C5[y,x]=B5[y,x] if not pm[y-1,x] and C5[y-1,x].mean()>60 else 0.85*B5[y,x]+0.15*C5[y-1,x]
print('cuff fleck px',int(pm.sum()))
S(B5,D+'/stages2/B_t04b.png'); S(C5,D+'/stages2/C_t04b.png')
