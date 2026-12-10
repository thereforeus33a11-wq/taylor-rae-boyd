"""contact sheets of guard regions: old | new per region, scaled, packed into pages"""
from common import *
import json, sys
def crop(img,b,pad=6):
    x0,y0,x1,y1=b; x0=max(x0-pad,0); y0=max(y0-pad,0); x1=min(x1+pad,img.shape[1]); y1=min(y1+pad,img.shape[0])
    return img[y0:y1,x0:x1]
def page(old,new,regs,out,maxw=1500,maxh=1500):
    tiles=[]
    for r in regs:
        b=r['box']; w=b[2]-b[0]; h=b[3]-b[1]
        s=3 if max(w,h)<=170 else 2 if max(w,h)<=260 else 1
        a=crop(old,b); c=crop(new,b)
        a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST); c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
        t=np.full((a.shape[0]+16,a.shape[1]*2+4,3),255,np.uint8); t[16:,:a.shape[1]]=a; t[16:,a.shape[1]+4:]=c
        cv2.putText(t,f"{b} x{s}",(2,12),cv2.FONT_HERSHEY_PLAIN,0.9,(255,0,255),1)
        tiles.append(t)
    # shelf pack
    pages=[];cur=[];x=y=rowh=0
    canvas=np.full((maxh,maxw,3),230,np.uint8)
    n=0
    for t in tiles:
        th,tw=t.shape[:2]
        if tw>maxw: t=cv2.resize(t,(maxw,int(th*maxw/tw))); th,tw=t.shape[:2]
        if x+tw>maxw: x=0; y+=rowh+4; rowh=0
        if y+th>maxh:
            pages.append(canvas); canvas=np.full((maxh,maxw,3),230,np.uint8); x=y=rowh=0
        canvas[y:y+th,x:x+tw]=t; x+=tw+4; rowh=max(rowh,th)
    pages.append(canvas)
    for i,p in enumerate(pages):
        ys=np.nonzero((p!=230).any(-1).any(-1))[0]
        p=p[:ys.max()+1] if len(ys) else p
        Image.fromarray(p).save(out.replace('.png',f'_{i}.png'))
    print(len(pages),'pages')
if __name__=='__main__':
    old=load(sys.argv[1]).astype(np.uint8); new=load(sys.argv[2]).astype(np.uint8)
    regs=json.load(open(sys.argv[3]))
    page(old,new,regs,sys.argv[4])
