# regression guard: v14 vs v13, flag outline ink that got lighter, thinner or softer (or vanished).
import sys; sys.path.insert(0,'tools')
from lib14 import *
from PIL import Image, ImageDraw
F13='../../fix13/herright/'
def analyse(a13,a14,tag):
    L13=lum(a13); L14=lum(a14)
    K13=L13<100; K14=L14<100
    lost=K13&~cv2.dilate(K14.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    ink=lambda L: np.clip((200-L)/186,0,1)
    M13=cv2.boxFilter(ink(L13),-1,(9,9),normalize=False); M14=cv2.boxFilter(ink(L14),-1,(9,9),normalize=False)
    thin=K13&(M13>12)&(M14<0.8*M13)
    def grad(L):
        gx=cv2.Sobel(L,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(L,cv2.CV_32F,0,1,ksize=3); g=np.sqrt(gx*gx+gy*gy)
        return cv2.dilate(g,np.ones((5,5),np.uint8))
    g13=grad(L13); g14=grad(L14)
    soft=K13&(g13>300)&(g14<0.75*g13)&(M14<=1.03*M13)
    flag=(lost|thin|soft)
    n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(flag.astype(np.uint8),np.ones((15,15),np.uint8)),connectivity=8)
    boxes=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]; m=(lab==i)
        boxes.append(dict(x0=x,y0=y,x1=x+w,y1=y+h,lost=int((lost&m).sum()),thin=int((thin&m).sum()),soft=int((soft&m).sum())))
    boxes.sort(key=lambda b:(b['y0'],b['x0']))
    print(tag,'lost',lost.sum(),'thin',thin.sum(),'soft',soft.sum(),'clusters',len(boxes))
    for k,b in enumerate(boxes): print(' %s%02d x %d-%d y %d-%d lost %d thin %d soft %d'%(tag,k,b['x0'],b['x1'],b['y0'],b['y1'],b['lost'],b['thin'],b['soft']))
    return boxes,np.stack([lost,thin,soft])
def sheet(a13,a14,boxes,masks,out,sc=3):
    tiles=[]
    for k,b in enumerate(boxes):
        x0=max(0,b['x0']-6); y0=max(0,b['y0']-6); x1=min(W,b['x1']+6); y1=min(H,b['y1']+6)
        A=Image.fromarray(np.clip(a13[y0:y1,x0:x1]+.5,0,255).astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
        B=Image.fromarray(np.clip(a14[y0:y1,x0:x1]+.5,0,255).astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
        Mk=B.copy(); d=ImageDraw.Draw(Mk); fl=masks.any(0)[y0:y1,x0:x1]
        for yy,xx in zip(*np.nonzero(fl)): d.point((xx*sc+sc//2,yy*sc+sc//2),fill=(255,0,0))
        T=Image.new('RGB',(A.width*3+12,A.height+14),(255,0,255)); T.paste(A,(0,14)); T.paste(B,(A.width+6,14)); T.paste(Mk,(2*A.width+12,14))
        ImageDraw.Draw(T).text((2,1),'%d: x %d-%d y %d-%d  v13 | v14 | flagged'%(k,x0,x1,y0,y1),fill='white')
        T.save(out%k)
if __name__=='__main__':
    import os
    tagC,tagB=sys.argv[1],sys.argv[2]; od=sys.argv[3]; os.makedirs(od,exist_ok=True)
    for nm,p13,p14 in [('C',F13+'clothed_v13.png',tagC),('B',F13+'bare_v13.png',tagB)]:
        a13=load(p13); a14=load(p14); boxes,masks=analyse(a13,a14,nm)
        for f in os.listdir(od):
            if f.startswith(nm+'_'): os.remove(os.path.join(od,f))
        sheet(a13,a14,boxes,masks,od+'/'+nm+'_%02d.png')
