# decoy compositing: figure mask -> strip model's white outline -> re-draw 5px grey-170 sticker outline
# -> scale/place to target geometry -> synthetic background fitted to the target's background statistics
import sys, json, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
from geom import fig_mask
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body'
H,W=2496,1664; TOP,BOT,CX=59,2442,827.74; OUTW=5; OUTV=170
def bg_model():
    a=np.asarray(Image.open(f'{S}/test/T0.png').convert('RGB')).astype(float)
    m=nd.binary_dilation(fig_mask(a.astype(np.uint8)),iterations=25); g=a.mean(2)
    yy,xx=np.mgrid[0:H,0:W]; y=yy/H; x=xx/W
    X=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],-1)
    sel=~m; coef=np.linalg.lstsq(X[sel],g[sel],rcond=None)[0]
    field=X@coef; res=(g-field)[sel]
    return field, float(res.std()), (a[sel].mean(0)-g[sel].mean())
def figure(p):
    a=np.asarray(Image.open(p).convert('RGB')); g=a.astype(float)
    raw=g.mean(2)>60
    m=fig_mask(a,60)
    # re-open enclosed background pockets (between arm and body): dark holes ringed by white outline
    holes,n=nd.label(m & ~nd.binary_closing(raw,iterations=3))
    for k in range(1,n+1):
        h=holes==k
        if h.sum()<400: continue
        ring=nd.binary_dilation(h,iterations=4)&~h
        border=np.concatenate([g[:10].reshape(-1,3),g[-10:].reshape(-1,3),g[:,:10].reshape(-1,3),g[:,-10:].reshape(-1,3)])
        bgc=np.median(border,0); px=g[h]
        if np.abs(px.mean(0)-bgc).max()<10 and px.std(0).max()<8 and (g[ring].min(1)>150).mean()>0.4: m&=~h
    # model outline thickness: median run of near-white pixels going inward from the mask edge
    d=nd.distance_transform_edt(m); wh=g.min(2)>150
    edge=np.argwhere((d>0)&(d<=1.5)); runs=[]
    gy,gx=np.gradient(d)
    for y,x in edge[::7]:
        vy,vx=gy[y,x],gx[y,x]; nrm=np.hypot(vy,vx)
        if nrm<1e-6: continue
        vy/=nrm; vx/=nrm; r=0
        for t in range(40):
            yy,xx=int(round(y+vy*t)),int(round(x+vx*t))
            if not(0<=yy<m.shape[0] and 0<=xx<m.shape[1]) or not wh[yy,xx]: break
            r+=1
        if r>0: runs.append(r)
    k=int(np.ceil(np.median(runs)))+1
    inner=nd.binary_erosion(m,iterations=k)
    # leftover model outline (where it is thicker than k): near-white pixels near the edge, connected to the stripped band
    band=m&~inner; d=nd.distance_transform_edt(m)
    cand=(g.min(2)>185)&(d<=2.2*k)
    lab,n=nd.label(cand|band); keep=np.unique(lab[band]); rem=np.isin(lab,keep[keep>0])&cand&inner
    a=a.copy(); a[rem]=170
    print('recoloured',int(rem.sum()),end=' ')
    lab,n=nd.label(inner); sizes=nd.sum(inner,lab,range(1,n+1)); inner=lab==(1+int(np.argmax(sizes)))
    inner=nd.binary_fill_holes(inner)
    print('outline px',k,end=' ')
    return a,inner
def build(src,out,seed):
    field,sd,chan=bg_model()
    a,inner=figure(src)
    full=nd.binary_dilation(inner,iterations=OUTW)
    ys,xs=np.where(full); h=ys.max()-ys.min()+1; s=(BOT-TOP+1)/h
    im=Image.fromarray(a); nw,nh=round(W*s),round(H*s)
    a2=np.asarray(im.resize((nw,nh),Image.LANCZOS)).astype(float)
    inn2=np.asarray(Image.fromarray(inner.astype(np.uint8)*255).resize((nw,nh),Image.LANCZOS))>127
    ys,xs=np.where(nd.binary_dilation(inn2,iterations=OUTW)); dy=TOP-ys.min(); dx=round(CX-xs.mean())
    A=np.zeros((H,W,3)); I=np.zeros((H,W),bool)
    def place(src,dst):
        y0,x0=max(0,dy),max(0,dx); y1,x1=min(H,dy+src.shape[0]),min(W,dx+src.shape[1])
        dst[y0:y1,x0:x1]=src[y0-dy:y1-dy,x0-dx:x1-dx]
    place(a2,A); place(inn2,I)
    rng=np.random.default_rng(seed)
    noise=nd.gaussian_filter(rng.normal(0,1,(H,W)),0.6); noise*=sd/noise.std()
    bg=(field+noise)[...,None]+chan[None,None,:]
    # outline alpha: 5px band, soft outer edge (matches the target's 67/123/170 ramp)
    din=nd.distance_transform_edt(~I)
    band_a=np.clip(OUTW+0.5-din,0,1)[...,None]
    out_img=bg*(1-band_a)+OUTV*band_a
    fa=np.asarray(Image.fromarray((I*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(float)[...,None]/255
    fa=np.where(I[...,None],np.maximum(fa,0.5),fa*0.6)
    out_img=out_img*(1-fa)+A*fa
    Image.fromarray(np.clip(out_img,0,255).round().astype(np.uint8)).save(out)
    return dict(scale=round(s,4),dx=dx,dy=dy)
if __name__=='__main__':
    for n in sys.argv[1:]:
        print(n,build(f'u{n}.png',f'{S}/decoys/D{n}.png',int(n)*7919))
