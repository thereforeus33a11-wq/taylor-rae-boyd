import numpy as np, cv2, glob, json
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(f): return np.asarray(Image.open(glob.glob(D+f+'*')[0]).convert('RGB')).astype(np.float32)
p1=load('9a2d88df'); p3=load('f0e82b9e'); p2=load('33a7fbe2')
m=json.load(open('c2_fine.json'))
for f,v in m.items():
    if 'full' in f: continue
    c=load(f); s=v['scale']; ox,oy=v['offset']
    if v['page']=='p2':
        page=p2; s2=s/2.97; ox2,oy2=ox/2.97,oy/2.97
    else:
        page=p1 if v['page']=='p1' else p3; s2=s; ox2,oy2=ox,oy
    # resample close-up into page grid
    Hc,Wc=c.shape[:2]
    x0=max(0,int(np.ceil(ox2))); y0=max(0,int(np.ceil(oy2)))
    x1=min(page.shape[1],int(ox2+s2*Wc)); y1=min(page.shape[0],int(oy2+s2*Hc))
    M=np.array([[1/s2,0,-ox2/s2],[0,1/s2,-oy2/s2]],np.float32)  # page->closeup
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    mx=xx/s2-ox2/s2; my=yy/s2-oy2/s2
    if s2<1: # closeup bigger -> blur first
        cb=cv2.GaussianBlur(c,(0,0),0.5/s2)
    else: cb=c
    warped=cv2.remap(cb,mx,my,cv2.INTER_LINEAR)
    pc=page[y0:y1,x0:x1]
    sk=(pc[...,0]>150)&(pc[...,0]>pc[...,1]+15)&(pc[...,1]>pc[...,2])&(warped[...,0]>140)
    # exclude edges
    gray=pc.mean(2); gx=np.abs(cv2.Sobel(gray,cv2.CV_32F,1,0))+np.abs(cv2.Sobel(gray,cv2.CV_32F,0,1))
    sk&=gx<40
    d=(warped-pc)[sk]
    corr=np.corrcoef(warped.mean(2).ravel(),pc.mean(2).ravel())[0,1]
    # detail: HF energy ratio of the close-up at its own res vs page region
    print(f, v['page'],'skin px',sk.sum(),'median dRGB',np.round(np.median(d,0),1),'p25',np.round(np.percentile(d,25,0),1),'p75',np.round(np.percentile(d,75,0),1),'corr',round(corr,3))
