import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
field=np.load('bgfield.npy'); H,W,_=field.shape
TGT_TOP,TGT_BOT,TGT_CX=76,2453,833
rng=np.random.default_rng(7)
def run(d, tol=14, hole_min=3000, out=None):
    a=np.asarray(Image.open(f'{d}_up.png').convert('RGB')).astype(float)
    h,w,_=a.shape
    edge=np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)])
    B=np.median(edge,0)
    near=np.abs(a-B).max(2)<tol
    lab,n=nd.label(near)
    bl=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bgm=np.isin(lab,list(bl))
    # enclosed flat holes (e.g. between arm and torso)
    sz=nd.sum(near,lab,range(1,n+1))
    for i,s in enumerate(sz,1):
        if i in bl or s<hole_min: continue
        reg=lab==i
        if np.abs(a[reg]-B).max(1).mean()<5: bgm|=reg
    fig=~bgm
    fig=nd.binary_opening(fig,iterations=2)
    l2,n2=nd.label(fig); s2=nd.sum(fig,l2,range(1,n2+1))
    keep=np.zeros(n2+1,bool); keep[1:]=s2>max(400,s2.max()*0.002); fig=keep[l2]
    fig=nd.binary_fill_holes(fig) if False else fig
    # alpha: inside fig=1; ring of 3px outside fig gets luminance-based alpha
    ring=nd.binary_dilation(fig,iterations=3)&~fig
    L=a.mean(2); LB=B.mean()
    alpha=fig.astype(float)
    al=np.clip((LB-L)/max(LB-30,1),0,1)
    alpha[ring]=al[ring]
    ys,xs=np.where(fig); top,bot=ys.min(),ys.max(); cx=(xs.min()+xs.max())/2
    s=(TGT_BOT-TGT_TOP)/(bot-top)
    # foreground premultiplied: F*alpha = a - (1-alpha)*B
    pre=a-(1-alpha[...,None])*B
    rgba=np.dstack([pre,alpha*255]).clip(0,255)
    nw,nh=round(w*s),round(h*s)
    im=Image.fromarray(np.dstack([pre.clip(0,255),alpha*255]).astype(np.uint8),'RGBA')
    # resize premultiplied channels and alpha
    P=np.asarray(Image.fromarray(pre.clip(0,255).astype(np.uint8)).resize((nw,nh),Image.LANCZOS)).astype(float)
    A=np.asarray(Image.fromarray((alpha*255).astype(np.uint8)).resize((nw,nh),Image.LANCZOS)).astype(float)/255
    ox=round(TGT_CX-cx*s); oy=round(TGT_TOP-top*s)
    canvas=field.copy()+rng.normal(0,1.2,field.shape)
    Pc=np.zeros_like(canvas); Ac=np.zeros((H,W))
    x0,y0=max(ox,0),max(oy,0); x1,y1=min(ox+nw,W),min(oy+nh,H)
    Pc[y0:y1,x0:x1]=P[y0-oy:y1-oy,x0-ox:x1-ox]; Ac[y0:y1,x0:x1]=A[y0-oy:y1-oy,x0-ox:x1-ox]
    outim=Pc+(1-Ac[...,None])*canvas
    res=Image.fromarray(outim.clip(0,255).round().astype(np.uint8),'RGB')
    res.save(out or f'../decoys/{d}.png', optimize=True)
    clipped = (ox<0) or (ox+nw>W) and (xs.max()*s+ox>W)
    print(d,'B',B.round(),'scale',round(s,3),'bbox',xs.min(),xs.max(),top,bot,'-> x',round(xs.min()*s+ox),round(xs.max()*s+ox))
for d in sys.argv[1:]: run(d)
