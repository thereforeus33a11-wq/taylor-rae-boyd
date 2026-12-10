import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
hl=A(R+'fly_closed/final/clothed_hisleft.png')
hro=A(R+'fly_closed/final/clothed_hisright.png',True)
hrn=A(R+'bulge_match/final/clothed_hisright.png',True)
lum=lambda a:a@np.array([0.299,0.587,0.114])
def masks(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; l=lum(a); ch=a.max(2)-a.min(2)
    skin=(r>105)&(r-g>12)&(r-b>8)&(l>75)
    neut=(ch<=2.5)&(np.abs(b-r)<=1.5)&(l<70)
    neut=ndi.binary_opening(neut,iterations=1)
    return skin,neut,l
def figure_back_front(a,y):
    l=lum(a[y]); bg=np.median(np.r_[l[:120],l[-120:]])
    fig=(np.abs(l-bg)>18)|((a[y].max(1)-a[y].min(1))>30)
    xs=np.nonzero(fig[300:1400])[0]+300
    # back edge: last run of >=4 figure px from the right
    f=fig.copy(); 
    back=None
    for x in range(1400,300,-1):
        if f[x-3:x+1].all(): back=x; break
    front=None
    for x in range(300,1400):
        if f[x:x+4].all(): front=x; break
    return front,back
def measure(a,name):
    skin,neut,l=masks(a)
    out={}
    # arm skin runs: track from row 840 at x ~ 905
    arm={}
    sk=ndi.binary_closing(skin,structure=np.ones((1,5)))
    prev=None
    for y in range(840,1260):
        lab,n=ndi.label(sk[y,780:1000])
        best=None
        for k in range(1,n+1):
            xs=np.nonzero(lab==k)[0]+780
            if len(xs)<10: continue
            if prev is None:
                if xs[0]<=905<=xs[-1]: best=(xs[0],xs[-1])
            else:
                ov=min(xs[-1],prev[1])-max(xs[0],prev[0])
                if ov>0.5*(prev[1]-prev[0]): 
                    if best is None or (xs[-1]-xs[0])>(best[1]-best[0]): best=(xs[0],xs[-1])
        if best is None: break
        if prev is not None and best[0]<prev[0]-5:  # merged with waist skin in front
            seg=l[y,prev[0]-6:prev[0]+6]; best=(prev[0]-6+int(np.argmin(seg))+1,best[1])
        arm[y]=best; prev=best
    ys=sorted(arm); out['arm_rows']=(ys[0],ys[-1])
    # blush centroid
    red=a[...,0]-a[...,1]
    base=np.median(np.concatenate([red[y,arm[y][0]+3:arm[y][1]-2] for y in range(1000,1150) if y in arm]))
    W=0;SY=0;SX=0;rowsum={}
    for y in range(850,1060):
        if y not in arm: continue
        x0,x1=arm[y]; s=np.clip(red[y,x0+3:x1-2]-base-15,0,None)
        W+=s.sum(); SY+=(s*y).sum(); SX+=(s*np.arange(x0+3,x1-2)).sum(); rowsum[y]=s.sum()
    out['blush_centroid']=(round(SX/W,1),round(SY/W,1))
    rs=ndi.gaussian_filter1d(np.array([rowsum.get(y,0) for y in range(850,1060)]),6)
    out['blush_peak_row']=850+int(np.argmax(rs))
    hm=[850+i for i,v in enumerate(rs) if v>0.5*rs.max()]; out['blush_halfmax']=(hm[0],hm[-1])
    # elbow back point: max back-edge deviation from chord rows 880-1040
    yy=np.array([y for y in range(880,1041) if y in arm]); xb=ndi.gaussian_filter1d(np.array([arm[y][1] for y in yy],float),2)
    ch=np.interp(yy,[yy[0],yy[-1]],[xb[0],xb[-1]]); i=int(np.argmax(xb-ch)); out['elbow_back_point']=(round(float(xb[i]),1),int(yy[i]))
    # elbow centre at blush row
    yb=int(round(out['blush_centroid'][1])); out['elbow_centre']=((arm[yb][0]+arm[yb][1])/2,yb)
    # cuff top: last arm skin row per column, columns across the forearm near its bottom
    ylast=ys[-1]
    x0,x1=arm[ylast-8]
    cuff={}
    for x in range(x0+2,x1-1):
        col=skin[ylast-60:ylast+40,x]
        idx=np.nonzero(col)[0]
        # last skin row of the contiguous run from above
        y=ylast-60
        while y<ylast+40 and skin[y,x]: y+=1
        # first glove row
        y2=y
        while y2<ylast+50 and not neut[y2,x]: y2+=1
        cuff[x]=y2
    xs=sorted(cuff); fr=xs[0]+2; bk=xs[-1]-2; md=xs[len(xs)//2]
    out['cuff_front']=(fr,cuff[fr]); out['cuff_back']=(bk,cuff[bk]); out['cuff_mid']=((xs[0]+xs[-1])/2,int(np.median([cuff[x] for x in xs[len(xs)//2-3:len(xs)//2+4]])))
    # glove component from cuff mid
    yc=out['cuff_mid'][1]; xm=int(out['cuff_mid'][0])
    lab,n=ndi.label(neut[yc-10:yc+260,xm-160:xm+120])
    seed=np.bincount(lab[12:24,150:170].ravel()[lab[12:24,150:170].ravel()>0]).argmax()
    g=ndi.binary_fill_holes(lab==seed)
    gy,gx=np.nonzero(g); out['glove_box']=(int(gx.min()+xm-160),int(gy.min()+yc-10),int(gx.max()+xm-160),int(gy.max()+yc-10)); out['glove_px']=int(g.sum())
    G=np.zeros(skin.shape,bool); G[yc-10:yc+260,xm-160:xm+120]=g
    # finger/thumb skin comps near glove, below cuff+40
    sub=skin.copy(); sub[G]=0
    region=np.zeros_like(sub); gb=out['glove_box']; region[gb[1]+30:gb[3]+120,gb[0]-30:gb[2]+30]=1
    lab,n=ndi.label(sub&region)
    dG=ndi.distance_transform_edt(~G)
    parts=[]
    for k in range(1,n+1):
        m=lab==k
        if m.sum()<40 or dG[m].min()>6: continue
        py,px=np.nonzero(m); parts.append(dict(top=int(py.min()),bot=int(py.max()),x0=int(px.min()),x1=int(px.max()),px=int(m.sum()),botx=float(px[py==py.max()].mean()),m=m))
    parts.sort(key=lambda p:p['top'])
    tops=[p['top'] for p in parts]
    thumb=parts[0] if len(parts)>1 and parts[0]['top']<np.median(tops[1:])-30 else None
    fingers=[p for p in parts if p is not thumb]; fingers.sort(key=lambda p:p['x0'])
    out['knuckle_row']=int(np.median([p['top'] for p in fingers]))
    # nail tips: neutral dark comps touching each finger's lower half; tip = lowest px of finger|nail
    nn=neut&~ndi.binary_dilation(G,iterations=2)
    nlab,_=ndi.label(nn)
    tips=[]; nailpx=0
    for p in ([thumb] if thumb else [])+fingers:
        ringm=ndi.binary_dilation(p['m'],iterations=3)&~p['m']
        ids=set(np.unique(nlab[ringm&(np.arange(2496)[:,None]>(p['top']+p['bot'])/2)]))-{0}
        um=p['m'].copy()
        for i_ in ids:
            cm=nlab==i_
            if cm.sum()<=600: um|=cm; nailpx+=int(cm.sum())
        uy,ux=np.nonzero(um); ty=int(uy.max()); tips.append((round(float(ux[uy==ty].mean()),1),ty,'thumb' if p is thumb else 'finger',p['bot']))
    out['tips']=tips; out['nail_px']=nailpx
    fing=[t for t in tips if t[2]=='finger']
    low=max(fing,key=lambda t:t[1]); out['lowest_fingertip']=low[:2]
    out['thumb_tip']=[t[:2] for t in tips if t[2]=='thumb']
    # forearm angle: centre line from elbow row to cuff-10
    yy=np.array([y for y in range(out['elbow_centre'][1],out['cuff_mid'][1]-10) if y in arm])
    cl=np.array([(arm[y][0]+arm[y][1])/2 for y in yy]); p=np.polyfit(yy,cl,1); out['forearm_angle_deg']=round(float(np.degrees(np.arctan(p[0]))),1)
    ec=out['elbow_centre']; cm=out['cuff_mid']; out['forearm_len']=round(float(np.hypot(cm[0]-ec[0],cm[1]-ec[1])),1)
    mt=np.mean([[t[0],t[1]] for t in fing],0); out['hand_len']=round(float(np.hypot(mt[0]-cm[0],mt[1]-cm[1])),1)
    # hip line relations
    def rel(pt):
        f,b=figure_back_front(a,int(pt[1])); return (round(b-pt[0],1), round(pt[0]-f,1))
    out['cuff_mid_back-x,x-front']=rel(cm); out['lowest_tip_back-x,x-front']=rel(out['lowest_fingertip'])
    if out['thumb_tip']: out['thumb_back-x,x-front']=rel(out['thumb_tip'][0])
    # elbow x - abdomen front (front edge of torso on that row)
    f,b=figure_back_front(a,ec[1]); out['elbow_x-front']=round(ec[0]-f,1)
    out['arm_edges_every20']={y:arm[y] for y in range(840,ys[-1],20)}
    return out,arm
res={}
for nm,a in [('hl',hl),('hro',hro),('hrn',hrn)]:
    o,arm=measure(a,nm); res[nm]=o
    np.save('arm_%s.npy'%nm,np.array([[y,arm[y][0],arm[y][1]] for y in sorted(arm)]))
for k in res['hl']:
    if k=='arm_edges_every20': continue
    print(k,'| hl',res['hl'][k],'| hr new',res['hrn'][k],'| hr old',res['hro'][k])
json.dump(res,open('arm_landmarks.json','w'),default=str,indent=1)
