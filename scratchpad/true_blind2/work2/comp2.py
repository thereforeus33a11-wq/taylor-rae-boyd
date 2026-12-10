# adapted from true_blind/work/comp.py: smooth-bg fit, ground-shadow removal, style post-process
import sys, json, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
field=np.load('bgfield.npy'); H,W,_=field.shape
T=json.load(open('target_geom.json')); TGT_TOP,TGT_BOT,TGT_CX=T['top'],T['bot'],T['cx']
P=json.load(open('post.json')) if len(sys.argv)>1 and sys.argv[1]=='--post' else {}
def bgfit(a):
    h,w,_=a.shape; m=np.zeros((h,w),bool); m[:12]=m[-12:]=True; m[:,:12]=m[:,-12:]=True
    yy,xx=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]
    X=np.stack([np.ones(m.sum()),xx[m],yy[m],xx[m]**2,yy[m]**2,xx[m]*yy[m]],1)
    out=np.zeros_like(a)
    Xa=np.stack([np.ones(h*w),xx.ravel(),yy.ravel(),xx.ravel()**2,yy.ravel()**2,(xx*yy).ravel()],1)
    for c in range(3):
        coef,*_=np.linalg.lstsq(X,a[...,c][m],rcond=None); out[...,c]=(Xa@coef).reshape(h,w)
    return out
def run(d, tol=14, out=None, post=None):
    a=np.asarray(Image.open(f'{d}_up.png').convert('RGB')).astype(float); h,w,_=a.shape
    B=bgfit(a); diff=a-B; dmax=np.abs(diff).max(2)
    near=dmax<tol
    lab,n=nd.label(near)
    bl=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bgm=np.isin(lab,list(bl))
    sz=nd.sum(near,lab,range(1,n+1))
    for i,s in enumerate(sz,1):
        if i in bl or s<3000: continue
        reg=lab==i
        if dmax[reg].mean()<5: bgm|=reg
    fig=~bgm
    # ground shadow: greyish, moderately darker than bg, in lowest 12% of figure
    ys,xs=np.where(fig); top,bot=ys.min(),ys.max()
    sat=a.max(2)-a.min(2); dl=-(diff.mean(2))
    shadow=(dl>0)&(dl<80)&(sat<22)&(np.arange(h)[:,None]>bot-(bot-top)*0.12)
    shadow&=~(a.mean(2)<70)
    fig&=~shadow
    fig=nd.binary_opening(fig,iterations=3)
    l2,n2=nd.label(fig); s2=nd.sum(fig,l2,range(1,n2+1))
    keep=np.zeros(n2+1,bool); keep[1:]=s2>max(800,s2.max()*0.002); fig=keep[l2]
    ring=nd.binary_dilation(fig,iterations=3)&~fig
    L=a.mean(2); LB=B.mean(2)
    alpha=fig.astype(float); al=np.clip((LB-L)/np.maximum(LB-30,1),0,1); alpha[ring]=al[ring]
    ys,xs=np.where(fig); top,bot=ys.min(),ys.max(); cx=(xs.min()+xs.max())/2
    # horizontal centre: use the torso (rows 25%-55% of height) so outstretched hands don't skew it
    r0,r1=int(top+(bot-top)*.25),int(top+(bot-top)*.55); tx=np.where(fig[r0:r1].any(0))[0]
    s=(TGT_BOT-TGT_TOP)/(bot-top)
    fgc=a.copy()
    if post:
        # style: desaturate, darken lines, soften
        g=fgc.mean(2,keepdims=True); fgc=g+(fgc-g)*post.get('sat',1.0)
        Lf=fgc.mean(2,keepdims=True); k=post.get('line',0.0)
        fgc=fgc*(1-k*np.clip((90-Lf)/90,0,1))
        fgc=np.clip((fgc-128)*post.get('contrast',1.0)+128+post.get('bright',0),0,255)
    pre=fgc*alpha[...,None]
    nw,nh=round(w*s),round(h*s)
    Pi=Image.fromarray(pre.clip(0,255).astype(np.uint8)).resize((nw,nh),Image.LANCZOS)
    Ai=Image.fromarray((alpha*255).astype(np.uint8)).resize((nw,nh),Image.LANCZOS)
    if post and post.get('blur',0)>0:
        Pi=Pi.filter(ImageFilter.GaussianBlur(post['blur'])); Ai=Ai.filter(ImageFilter.GaussianBlur(post['blur']))
    Pp=np.asarray(Pi).astype(float); A=np.asarray(Ai).astype(float)/255
    ox=round(TGT_CX-cx*s); oy=round(TGT_TOP-top*s)
    canvas=field.astype(float).copy()
    Pc=np.zeros_like(canvas); Ac=np.zeros((H,W))
    x0,y0=max(ox,0),max(oy,0); x1,y1=min(ox+nw,W),min(oy+nh,H)
    Pc[y0:y1,x0:x1]=Pp[y0-oy:y1-oy,x0-ox:x1-ox]; Ac[y0:y1,x0:x1]=A[y0-oy:y1-oy,x0-ox:x1-ox]
    o=Pc+(1-Ac[...,None])*canvas
    rng=np.random.default_rng(abs(hash(d))%2**32)
    o=o+rng.normal(0,(post or {}).get('grain',1.0),o.shape[:2])[...,None]
    Image.fromarray(o.clip(0,255).round().astype(np.uint8),'RGB').save(out or f'{d}_comp.png',optimize=True)
    print(d,'scale',round(s,3),'x',round(xs.min()*s+ox),round(xs.max()*s+ox),'torso_cx',round(((tx.min()+tx.max())/2)*s+ox),'y',round(top*s+oy),round(bot*s+oy))
if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--post']
    for d in args: run(d, post=(P.get(d) or P.get('all')) if P else None)
