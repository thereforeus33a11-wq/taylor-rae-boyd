import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/legs')
from common import *
src=load(FIX+'merged.png'); out=src.copy()
L=src.mean(-1)
INK=np.array([9.,3.,2.])
# ---------- image-right foot: remove the sidewall ----------
# measured ankle-contour centres (strict ink runs), smoothed
ank_y=np.arange(2276,2339,2)
def centre(y,x0=1096,x1=1108):
    r=L[y,x0:x1]; w=np.clip((90-r)/80,0,1)
    # restrict to the first dark run from the left
    xs=np.arange(x0,x1); m=r<45
    i=np.argmax(m); j=i
    while j<len(m) and m[j]: j+=1
    s=max(0,i-1); e=min(len(r),j+1)
    return float((xs[s:e]*w[s:e]).sum()/w[s:e].sum())
ac=np.array([centre(y) for y in ank_y])
acs=np.convolve(np.pad(ac,2,mode='edge'),np.ones(5)/5,mode='valid')
print('ankle centres',list(zip(ank_y,acs.round(2))))
foot_y=np.arange(2370,2409,2)
fc=np.array([centre(y,1100,1112) for y in foot_y])
fcs=np.convolve(np.pad(fc,2,mode='edge'),np.ones(5)/5,mode='valid')
print('foot centres',list(zip(foot_y,fcs.round(2))))
path=[];wid=[]
for y,x in zip(ank_y,acs): path.append((x,y)); wid.append(3.7)
# strap top-right corner and cap (x~1110.6), bottom corner, into foot contour
for p,w in [((1103.2,2339.4),3.5),((1104.6,2340.8),3.3),((1106.8,2341.2),3.2),((1108.6,2341.7),3.1),((1109.9,2342.9),3.0),((1110.5,2344.8),3.0),
            ((1110.6,2350),3.0),((1110.6,2356),3.0),((1110.6,2361.2),3.0),((1110.1,2363.2),3.0),((1108.9,2364.5),3.1),((1107.3,2365.3),3.2),((1106.2,2366.6),3.3),((1105.9,2368.3),3.4)]:
    path.append(p); wid.append(w)
for y,x in zip(foot_y,fcs): path.append((x,y)); wid.append(3.4)
# sole outer contour branching off at ~2408 and easing into the existing contour (~1115.9 at 2434-2440)
for p,w in [((1110.4,2411),3.45),((1111.0,2414),3.5),((1111.8,2417),3.5),((1112.7,2420),3.55),((1113.6,2423),3.6),((1114.4,2426),3.6),((1115.1,2429),3.6),((1115.6,2432),3.6),((1115.9,2435),3.6),((1115.9,2438),3.5)]:
    path.append(p); wid.append(w)
box=(1080,2270,1135,2442); x0,y0,x1,y1=box
# inside polygon: path + close on the left
poly=[(1070,2266)]+path+[(1115.9,2450),(1070,2450)]
inside=poly_cov(poly,box)
cov=stroke_cov(path,wid,box)
reg=src[y0:y1,x0:x1].copy()
bg=bgtex(src,y0,y1,x0,x1)
# underpaint just inside the vertical segments with the local interior colour
P=np.array(path)
def cx_at(y):
    # x of path at row y (first crossing)
    for (xa,ya),(xb,yb) in zip(P[:-1],P[1:]):
        if ya<=y<=yb and yb>ya: return xa+(xb-xa)*(y-ya)/(yb-ya)
    return None
under=reg.copy()
for yy in range(y0,y1):
    zone=None
    if 2283<=yy<=2337: zone='skin'
    elif 2345<=yy<=2361: zone='plum'
    elif 2369<=yy<=2409: zone='skin'
    if zone is None: continue
    c=cx_at(yy)
    if c is None: continue
    xs=int(np.floor(c-4.6)); samp=src[yy,xs:xs+2].mean(0)
    for x in range(int(np.floor(c-2.8)), int(np.ceil(c))+1):
        under[yy-y0,x-x0]=samp
# bg outside (only below 2283, above which the outside is already background)
ins=inside.copy(); ins[:2283-y0]=1.0; ins[2434-y0:]=1.0
nonbg=(np.abs(reg-202).max(-1)>6).astype(np.uint8)
nonbg=cv2.dilate(nonbg,np.ones((5,5),np.uint8))>0
bgx=np.where(nonbg[...,None],bg,reg)
base=ins[...,None]*under+(1-ins[...,None])*bgx
# stroke: fade-in over 2276-2280 so the join with the untouched contour is seamless (same centre/width)
c2=cov.copy()
for yy in range(y0,y1):
    f=np.clip((yy-2276)/4.0,0,1)*np.clip((2441-yy)/3.0,0,1)
    c2[yy-y0]*=f
res=c2[...,None]*INK+(1-c2[...,None])*base
# only commit rows/cols that are within the editing zone (x>=1096 or near contour)
out[y0:y1,x0:x1]=res
# ---------- image-left foot: blue-grey patches -> lit plum ----------
def fix_patch(bx0,bx1,by0,by1,K,Pc,Q,seam_right):
    T_out=hexc('6E3A55'); LK=K.mean(); LP=Pc.mean(); LQ=Q.mean()
    for yy in range(by0,by1+1):
        row=src[yy]
        pm=[x for x in range(bx0,bx1+1) if row[x][2]>row[x][0]+2 and row[x].mean()>35]
        if not pm: continue
        xl=min(pm); xr=max(pm)
        xs=list(range(xl,xr+1))
        strong=sum(1 for x in pm if row[x].mean()>100)>=3
        sr=seam_right and strong
        if sr and xr+1<=bx1:
            c=row[xr+1]
            if 25<c.mean()<LQ-3 and not (c[2]>c[0]+2): xs.append(xr+1)
        span=max(2.0,xs[-1]-xl)
        mid=(xl+xs[-1])/2.0
        for x in xs:
            c=row[x]
            t=np.clip((LP-c.mean())/(LP-LK),0,1)
            if sr and x>mid: t=0.0
            s_=np.clip((x-xl)/span,0,1); s_=s_*s_*(3-2*s_)
            T=T_out*(1-s_)+Q*s_
            out[yy,x]=t*K+(1-t)*T
# endmembers sampled locally
_b=src[2356:2376,596:608].reshape(-1,3); K1=_b[_b.mean(1)<20].mean(0); P1=src[2360:2372,603:605].reshape(-1,3).mean(0); Q1=src[2362:2374,609:612].reshape(-1,3).mean(0)
_b=src[2452:2478,588:600].reshape(-1,3); K2=_b[_b.mean(1)<20].mean(0); P2=src[2462:2474,593:595].reshape(-1,3).mean(0); Q2=src[2466:2476,600:604].reshape(-1,3).mean(0)
print('box1 K P Q',K1.round(),P1.round(),Q1.round()); print('box2 K P Q',K2.round(),P2.round(),Q2.round())
fix_patch(596,607,2352,2378,K1,P1,Q1,True)
fix_patch(588,599,2450,2480,K2,P2,Q2,False)
save(out,W+'s1.png')
d=(np.round(out)!=src).any(-1); ys,xs=np.where(d); print('changed px',d.sum(),'bbox',xs.min(),xs.max(),ys.min(),ys.max())
