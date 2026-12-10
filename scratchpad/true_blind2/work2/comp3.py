# r2 compositor (adapted from comp2.py / true_blind comp.py): row-wise bg estimate, shadow removal,
# style post (per-decoy saturation, black lift toward target's dark tone), target bg field + target bg texture
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
field=np.load('bgfield.npy').astype(float); RES=np.nan_to_num(np.load('bgresid.npy').astype(float)); H,W,_=field.shape
T=json.load(open('target_geom.json')); TT,TB,TCX=T['top'],T['bot'],T['cx']
POST=json.load(open('post3.json'))
def run(d):
    p=POST[d]; a=np.asarray(Image.open(f'{d}_up.png').convert('RGB')).astype(float); h,w,_=a.shape
    E=30; edge=np.concatenate([a[:,:E],a[:,-E:]],1); B=np.median(edge,1)            # per-row bg colour
    B=nd.uniform_filter1d(B,25,axis=0)[:,None,:]*np.ones((1,w,1))
    LB_=B.mean(2); diff=a-B; dmax=np.abs(diff).max(2); near=dmax<p.get('tol',16)
    lab,n=nd.label(near); bl=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bgm=np.isin(lab,list(bl))
    sz=nd.sum(near,lab,range(1,n+1))
    for i,s in enumerate(sz,1):
        if i not in bl and s>=p.get('pocket',400) and dmax[lab==i].mean()<p.get('pocketd',8): bgm|=lab==i
    fig=~bgm
    ys,xs=np.where(fig); top,bot=ys.min(),ys.max()
    sat=a.max(2)-a.min(2); dl=-(diff.mean(2)); L=a.mean(2)
    low=np.arange(h)[:,None]>bot-(bot-top)*p.get('shfrac',0.10)
    shadow=low&(dl>0)&(dl<p.get('shdl',110))&(sat<p.get('shsat',30))&(L>p.get('shL',55))
    fig&=~shadow
    fig=nd.binary_opening(fig,iterations=3)
    l2,n2=nd.label(fig); s2=nd.sum(fig,l2,range(1,n2+1)); keep=np.zeros(n2+1,bool); keep[1:]=s2>max(800,s2.max()*0.002); fig=keep[l2]
    fig=nd.binary_fill_holes(fig) if p.get('fill',False) else fig
    # strip the light 'sticker' outline drawn outside the figure's dark contour line
    dark=fig&(L<100); inner=nd.binary_fill_holes(nd.binary_closing(dark,iterations=2))|nd.binary_erosion(fig,iterations=12)
    band=fig&nd.binary_dilation(~fig,iterations=p.get('halo',10))
    fig&=~(band&~inner&(L>LB_+3))
    # light, low-saturation pockets near the silhouette (bg seen between stray hair strands) -> background
    cand=fig&(sat<30)&(L>LB_-6); cand&=np.arange(h)[:,None]<top+(bot-top)*0.85
    lc,nc=nd.label(cand); near_bg=nd.binary_dilation(~fig,iterations=p.get('pk',30))
    idx=np.arange(1,nc+1); ar=nd.sum(cand,lc,idx); nb=nd.sum(near_bg,lc,idx)
    drop=np.zeros(nc+1,bool); drop[1:]=(ar<20000)&(nb>0.6*ar); fig&=~drop[lc]
    for _ in range(2):   # near-white slivers trapped between strands at the silhouette edge
        wb=fig&nd.binary_dilation(~fig,iterations=6); fig&=~(wb&(L>LB_+20)&(sat<28))
    fig=nd.binary_opening(fig,iterations=1)
    l2,n2=nd.label(fig); s2=nd.sum(fig,l2,range(1,n2+1)); keep=np.zeros(n2+1,bool); keep[1:]=s2>max(800,s2.max()*0.002); fig=keep[l2]
    ring=nd.binary_dilation(fig,iterations=3)&~fig
    LB=B.mean(2); alpha=fig.astype(float); al=np.clip((LB-L)/np.maximum(LB-30,1),0,1); alpha[ring]=al[ring]
    ys,xs=np.where(fig); top,bot=ys.min(),ys.max()
    r0,r1=int(top+(bot-top)*.25),int(top+(bot-top)*.55); tx=np.where(fig[r0:r1].any(0))[0]; cx=(tx.min()+tx.max())/2
    s=(TB-TT)/(bot-top)
    fg=a.copy(); g=fg.mean(2,keepdims=True); fg=g+(fg-g)*p.get('sat',1.0)
    c=np.array(p.get('black',[9,7,8]),float); fg=c+fg*(1-c/255)                     # lift pure black toward target's dark tone
    pre=fg*alpha[...,None]; nw,nh=round(w*s),round(h*s)
    Pp=np.asarray(Image.fromarray(pre.clip(0,255).astype(np.uint8)).resize((nw,nh),Image.LANCZOS)).astype(float)
    A=np.asarray(Image.fromarray((alpha*255).astype(np.uint8)).resize((nw,nh),Image.LANCZOS)).astype(float)/255
    ox=round(TCX-cx*s); oy=round(TT-top*s)
    canvas=field+RES; Pc=np.zeros_like(canvas); Ac=np.zeros((H,W))
    x0,y0=max(ox,0),max(oy,0); x1,y1=min(ox+nw,W),min(oy+nh,H)
    Pc[y0:y1,x0:x1]=Pp[y0-oy:y1-oy,x0-ox:x1-ox]; Ac[y0:y1,x0:x1]=A[y0-oy:y1-oy,x0-ox:x1-ox]
    rng=np.random.default_rng(abs(hash(d))%2**32)
    Pc=Pc+Ac[...,None]*rng.normal(0,p.get('grain',1.2),(H,W))[...,None]
    o=Pc+(1-Ac[...,None])*canvas
    Image.fromarray(o.clip(0,255).round().astype(np.uint8),'RGB').save(f'{d}_comp.png')
    print(d,'scale',round(s,3),'x',round(xs.min()*s+ox),round(xs.max()*s+ox),'torso_cx',round(cx*s+ox),'y',round(top*s+oy),round(bot*s+oy))
for d in sys.argv[1:]: run(d)
