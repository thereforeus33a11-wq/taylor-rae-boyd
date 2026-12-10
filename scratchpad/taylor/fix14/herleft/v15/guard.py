"""regression guard: changed regions between an old and a new image (excluding the freckle layer),
with an ink check per region (did any outline get lighter or thinner?)"""
from common import *
import sys, json
def regions(old,new,layer_mask=None,thr=6,grow=6,minpx=4):
    d=np.abs(old.astype(int)-new.astype(int)).max(-1)>thr
    if layer_mask is not None: d&=~layer_mask
    dd=cv2.dilate(d.astype(np.uint8),np.ones((2*grow+1,2*grow+1),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(dd)
    out=[]
    Lo=lum(old); Ln=lum(new)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        m=(lab==i)&d
        if m.sum()<minpx: continue
        reg=(lab==i)
        io=((Lo<90)&reg).sum(); inn=((Ln<90)&reg).sum()
        do=np.clip(110-Lo,0,None)[reg].sum(); dn=np.clip(110-Ln,0,None)[reg].sum()
        out.append(dict(box=[int(x),int(y),int(x+w),int(y+h)],changed=int(m.sum()),ink_old=int(io),ink_new=int(inn),
                        dark_old=float(do),dark_new=float(dn)))
    return out
if __name__=='__main__':
    old=load(sys.argv[1]); new=load(sys.argv[2])
    lm=None
    if len(sys.argv)>4 and sys.argv[4]!='-':
        z=np.load(sys.argv[4]); L=np.zeros(old.shape,np.float32); y0,y1,x0,x1=z['box']; L[y0:y1,x0:x1]=z['layer']
        lm=np.abs(L).max(-1)>1e-4
        lm=cv2.dilate(lm.astype(np.uint8),np.ones((3,3),np.uint8))>0
    r=regions(old,new,lm)
    json.dump(r,open(sys.argv[3],'w'),indent=0)
    print(len(r),'regions')
    for q in r:
        flag=''
        if q['dark_old']>200 and q['dark_new']<0.9*q['dark_old']: flag='INK-LIGHTER'
        print(q['box'],q['changed'],q['ink_old'],q['ink_new'],round(q['dark_new']/max(q['dark_old'],1),2),flag)
