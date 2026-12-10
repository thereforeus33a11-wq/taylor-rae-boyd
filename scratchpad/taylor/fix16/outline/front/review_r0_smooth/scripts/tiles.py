import numpy as np, sys, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/fix16/outline/front/review_r0_smooth/'
T=110; SC=4
def load(p):
    a=np.array(Image.open(p)); return a
prot=load(S+'/fix16/outline/tools/masks/protect_front_bare.png'); prot=(prot if prot.ndim==2 else prot[...,0])>0
def tiles_for(k):
    m=load(S+f'/fix16/outline/front/{k}_silhouette_mask.png'); m=(m if m.ndim==2 else m[...,0])>0
    cm=load(S+f'/fix16/outline/front/{k}_outline_change_mask.png'); cm=(cm if cm.ndim==2 else cm[...,0])>0
    bd=m & ~ndi.binary_erosion(m,iterations=1)
    bd[:,:2]=0; bd[:,-2:]=0; bd[:2]=0; bd[-2:]=0
    bd=ndi.binary_dilation(bd,iterations=2) & ~prot
    out=[]
    for y0 in range(440,2420,T):
        for x0 in range(430,1200,T):
            b=bd[y0:y0+T,x0:x0+T].sum(); c=cm[y0:y0+T,x0:x0+T].sum()
            if b>30 or c>30: out.append((x0,y0,int(b),int(c)))
    return out,cm
def sheet(img,tl,name,ncol=4,nrow=4,cmask=None):
    H=T*SC; lab=16
    pages=[]
    for p in range(0,len(tl),ncol*nrow):
        chunk=tl[p:p+ncol*nrow]
        rows=(len(chunk)+ncol-1)//ncol
        sh=Image.new('RGB',(ncol*(H+6),rows*(H+lab+6)),(255,255,255))
        d=ImageDraw.Draw(sh)
        for i,t in enumerate(chunk):
            x0,y0=t[0],t[1]
            crop=img.crop((x0,y0,x0+T,y0+T)).resize((H,H),Image.NEAREST)
            cx=(i%ncol)*(H+6); cy=(i//ncol)*(H+lab+6)
            sh.paste(crop,(cx,cy+lab))
            # ticks every 10 px
            for j in range(0,T+1,10):
                d.line([(cx+j*SC,cy+lab-4),(cx+j*SC,cy+lab-1)],fill=(0,0,0))
            d.text((cx+2,cy+1),f'{name} x{x0}-{x0+T} y{y0}-{y0+T}'+(f' chg{t[3]}' if len(t)>3 else ''),fill=(200,0,0))
        fn=R+f'crops/{name}_p{p//(ncol*nrow):02d}.png'; sh.save(fn); pages.append(fn)
    return pages
if __name__=='__main__':
    k=sys.argv[1]; ver=sys.argv[2]
    tl,cm=tiles_for(k)
    p=S+f'/fix16/outline/front/{k}_v16outline.png' if ver=='v16' else S+f'/fix14/front/{k}_v14.png'
    img=Image.open(p).convert('RGB')
    pages=sheet(img,tl,f'{k}_{ver}')
    json.dump(tl,open(R+f'crops/{k}_tiles.json','w'))
    print(len(tl),'tiles',len(pages),'pages')
