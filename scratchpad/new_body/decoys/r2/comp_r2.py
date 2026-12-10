# Round 2 decoy compositing: comp.py's figure extraction + a style pass toward the target's rendering
# (soft/painterly, muted, lifted blacks, thin faint lines, matte highlights), uneven soft sticker outline,
# and a blotchy background synthesised from the target background's power spectrum.
import sys, json, numpy as np, cv2
from PIL import Image, ImageFilter
from scipy import ndimage as nd
WK='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/decoys/work'
sys.path.insert(0,WK)
import comp
from comp import S,H,W,TOP,BOT,CX
from geom import fig_mask
P=dict(soft=0.5, bil_sc=22, bil_ss=4, line=0.4, blk=9, top=236, knee=208, spec=0.85, toe=7, fill=13, mottle=1.4)
def smooth_field(shape,sigma,rng):
    f=nd.gaussian_filter(rng.normal(0,1,shape),sigma); return f/f.std()
def bg_psd():
    a=np.asarray(Image.open(f'{S}/test/T0.png').convert('RGB')).astype(float); g=a.mean(2)
    field,sd,chan=comp.bg_model(); res=g-field; N=256; acc=0
    for y,x in [(16,16),(16,W-16-N),(H-16-N,16),(H-16-N,W-16-N),(300,16),(300,W-16-N)]:
        p=res[y:y+N,x:x+N]; p=p-p.mean(); acc=acc+np.abs(np.fft.fft2(p*np.outer(np.hanning(N),np.hanning(N))))**2
    fy=np.fft.fftfreq(N)[:,None]; fx=np.fft.fftfreq(N)[None,:]; r=np.hypot(fy,fx)
    bins=np.linspace(0,0.71,60); idx=np.digitize(r,bins)
    rad=np.array([acc[idx==k].mean() if (idx==k).any() else np.nan for k in range(1,len(bins))])
    ctr=(bins[:-1]+bins[1:])/2; ok=~np.isnan(rad)
    return field,sd,chan,ctr[ok],np.log(rad[ok])
def synth_bg(seed):
    field,sd,chan,fr,lp=bg_psd(); rng=np.random.default_rng(seed)
    fy=np.fft.fftfreq(H)[:,None]; fx=np.fft.fftfreq(W)[None,:]; r=np.hypot(fy,fx)
    amp=np.sqrt(np.exp(np.interp(r,fr,lp))); amp[0,0]=0
    n=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0,1,(H,W)))*amp)); n/=n.std()
    n=n+0.45*smooth_field((H,W),40,rng)   # extra large-scale blotches
    n=nd.gaussian_filter(n,0.9); n*=0.56*sd/n.std()   # tuned so local std, run-lengths and PNG size match the target's background
    n=n+0.95*smooth_field((H,W),30,rng)   # broad blotches: the target's background varies more at large scale than locally
    # the target's background is integer grey with R==G everywhere and B one level lower on a few pixels: copy that structure
    grey=np.round(field+n+chan[:2].mean())
    bdrop=(rng.random((H,W))<0.03)
    bg=np.stack([grey,grey,grey-bdrop],-1).astype(float)
    return bg
def stylize(a,inner,satf):
    a=a.astype(np.float32); L=a.mean(2)
    # 1 matte: squash specular highlights sitting on dark surfaces (boots, denim, vinyl)
    mx=a.max(2); mn=a.min(2); sat=(mx-mn)/np.maximum(mx,1)
    base=cv2.GaussianBlur(cv2.erode(L,np.ones((21,21),np.uint8)),(0,0),8)   # the dark surface under a gloss streak
    dark=np.clip((70-base)/40,0,1); neutral=np.clip((0.35-sat)/0.2,0,1)
    yy=np.arange(L.shape[0],dtype=np.float32)[:,None]/L.shape[0]
    low=np.clip((yy-0.58)/0.06,0,1)   # legs and boots only (below the hands): gloss on jeans/boots
    w=np.clip((L-base-25)/60,0,1)*dark*neutral*low
    w=cv2.GaussianBlur(w,(0,0),1.5)
    L2=base+(L-base)*(1-P['spec']*w); a=a*(L2/np.maximum(L,1))[...,None]
    # large flat black fills (not thin lines) -> dark grey, like the target's matte black fabric
    L=a.mean(2); fill=(L<32).astype(np.uint8)
    fill=cv2.morphologyEx(cv2.morphologyEx(fill,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((13,13),np.uint8)).astype(np.float32)
    fill=cv2.GaussianBlur(cv2.erode(fill,np.ones((3,3),np.uint8)),(0,0),4)
    a=a+(P['fill']*fill*np.clip(1-L/60,0,1))[...,None]
    # 2 thin + lighten the dark lineart: blend toward a grey dilation where a pixel is much darker than its surround
    L=a.mean(2); med=cv2.medianBlur(np.clip(L,0,255).astype(np.uint8),9).astype(np.float32)
    lw=np.clip((med-L-12)/40,0,1)*P['line']
    dil=cv2.dilate(a,np.ones((3,3),np.uint8)); a=a*(1-lw[...,None])+dil*lw[...,None]
    # 3 soften: down/up resample + edge-preserving smoothing (airbrushed gradients)
    h,wid=L.shape; s=P['soft']
    a=cv2.resize(cv2.resize(a,(round(wid*s),round(h*s)),interpolation=cv2.INTER_AREA),(wid,h),interpolation=cv2.INTER_CUBIC)
    a=cv2.bilateralFilter(np.clip(a,0,255).astype(np.float32),9,P['bil_sc'],P['bil_ss'])
    # 4 mute saturation
    hsv=cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
    skin=np.clip(1-np.abs(hsv[...,0]-12)/10,0,1)*np.clip((hsv[...,2]-90)/40,0,1)*np.clip((150-hsv[...,1])/40,0,1)
    sf=satf+(max(satf,0.92)-satf)*skin   # keep warm skin tones closer to the target's pink skin
    Lm=a.mean(2,keepdims=True); a=Lm+(a-Lm)*sf[...,None]
    # 5 tone: lift blacks, cap whites (target's figure spans ~9..232)
    a=P['blk']+a*(255-P['blk'])/255.0
    k=P['knee']; a=np.where(a>k,k+(P['top']-k)*(1-np.exp(-(a-k)/(P['top']-k))),a)   # soft shoulder: whites top out near the target's ~232
    x=np.maximum(a-P['blk'],0); a=a+P['toe']*(x/18)*np.exp(1-x/18)   # lift black fabric to dark grey, keep lines dark
    # 6 faint painterly mottle
    rng=np.random.default_rng(int(a.sum())%2**31)
    a=a+(P['mottle']*smooth_field(L.shape,2.5,rng))[...,None]*(0.4+0.6*(1-np.clip(Lm/200,0,1)))
    return np.clip(a,0,255)
def build(src,out,seed,satf):
    bg=synth_bg(seed)
    a,inner=comp.figure(src)
    a=stylize(a,inner,satf).round().astype(np.uint8)
    full=nd.binary_dilation(inner,iterations=comp.OUTW)
    ys,xs=np.where(full); h=ys.max()-ys.min()+1; s=(BOT-TOP+1)/h
    nw,nh=round(W*s),round(H*s)
    a2=np.asarray(Image.fromarray(a).resize((nw,nh),Image.LANCZOS)).astype(float)
    inn2=np.asarray(Image.fromarray(inner.astype(np.uint8)*255).resize((nw,nh),Image.LANCZOS))>127
    ys,xs=np.where(nd.binary_dilation(inn2,iterations=comp.OUTW)); dy=TOP-ys.min(); dx=round(CX-xs.mean())
    A=np.zeros((H,W,3)); I=np.zeros((H,W),bool)
    def place(src,dst):
        y0,x0=max(0,dy),max(0,dx); y1,x1=min(H,dy+src.shape[0]),min(W,dx+src.shape[1])
        dst[y0:y1,x0:x1]=src[y0-dy:y1-dy,x0-dx:x1-dx]
    place(a2,A); place(inn2,I)
    rng=np.random.default_rng(seed+1)
    din=nd.distance_transform_edt(~I)
    wfield=4.4+0.55*smooth_field((H,W),18,rng)            # uneven width ~3.4-5.4 px
    vfield=165+5*smooth_field((H,W),30,rng)               # slightly varying grey
    band=np.clip(wfield+0.5-din,0,1)
    band=cv2.GaussianBlur(band.astype(np.float32),(0,0),0.9)  # soft, slightly fuzzy edge
    img=bg*(1-band[...,None])+vfield[...,None]*band[...,None]
    fa=np.asarray(Image.fromarray((I*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))).astype(float)[...,None]/255
    fa=np.where(I[...,None],np.maximum(fa,0.5),fa*0.6)
    img=img*(1-fa)+A*fa
    Image.fromarray(np.clip(img,0,255).round().astype(np.uint8)).save(out)
    return dict(scale=round(s,4),dx=int(dx),dy=int(dy),satf=satf)
def satc(p):
    a=np.asarray(Image.open(p).convert('RGB')); hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV).astype(float)
    m=nd.binary_erosion(fig_mask(a,60),iterations=10); return hsv[...,1][m&(hsv[...,2]>60)].mean()
R2='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/decoys/r2'
SRC={'1':f'{WK}/u1.png','2':f'{WK}/u2.png','3':f'{WK}/u3.png','4':f'{WK}/u4.png','5':f'{R2}/u5r2.png','6':f'{WK}/u6.png','7':f'{WK}/u7.png'}
def fix_d1_lip(src,dst):
    # D1: the model drew the lip line/ring as a saturated blue smear; make it a neutral dark line like the rest of the mouth
    a=np.asarray(Image.open(src).convert('RGB')).copy(); hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV)
    box=np.zeros(a.shape[:2],bool); box[290:380,740:890]=True
    m=box&(hsv[...,0]>95)&(hsv[...,0]<140)&(hsv[...,1]>50)
    m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&box&(hsv[...,1]>25)&(hsv[...,0]>90)&(hsv[...,0]<145)
    L=a[m].astype(float).mean(1)
    a[m]=np.stack([L*1.02,L*0.95,L*0.95],1).clip(0,255).astype(np.uint8)
    Image.fromarray(a).save(dst); return int(m.sum())
def fix_d5_scribble(src,dst):
    # D5: the model left a small light pseudo-signature squiggle in the hair (her left side); paint it out with the hair around it
    a=np.asarray(Image.open(src).convert('RGB')).copy(); g=a.astype(float).mean(2)
    box=np.zeros(g.shape,bool); box[452:494,946:1012]=True
    m=(box&(g>95)).astype(np.uint8); m=cv2.dilate(m,np.ones((5,5),np.uint8))
    a=cv2.inpaint(a,m,6,cv2.INPAINT_TELEA); Image.fromarray(a).save(dst); return int(m.sum())
if __name__=='__main__':
    import os
    outdir=sys.argv[1]; os.chdir(WK)
    for n in sys.argv[2:]:
        src=SRC[n]
        if n=='1':
            print('lip px',fix_d1_lip(src,f'{R2}/u1_lipfix.png')); src=f'{R2}/u1_lipfix.png'
        if n=='5':
            print('scribble px',fix_d5_scribble(src,f'{R2}/u5r2_fix.png')); src=f'{R2}/u5r2_fix.png'
        sc=satc(src); f=float(np.clip(0.85*(55/sc)**0.5,0.55,0.85))
        print(n,os.path.basename(src),build(src,f'{outdir}/D{n}.png',int(n)*7919+17,round(f,3)),flush=True)
