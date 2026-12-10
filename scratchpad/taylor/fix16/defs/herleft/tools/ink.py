import hl, numpy as np, cv2, sys
def Lab(k): return cv2.cvtColor(hl.load(k),cv2.COLOR_RGB2LAB).astype(np.float32)
def fwhm(p):
    # p: darkness profile (positive), return width at half max with subpixel interpolation
    m=p.max(); 
    if m<=0: return 0
    h=m/2; i=int(p.argmax())
    l=i
    while l>0 and p[l-1]>h: l-=1
    r=i
    while r<len(p)-1 and p[r+1]>h: r+=1
    # interpolate edges
    le=l-((p[l]-h)/(p[l]-p[l-1]) if l>0 and p[l]!=p[l-1] else 0)
    re=r+((p[r]-h)/(p[r]-p[r+1]) if r<len(p)-1 and p[r]!=p[r+1] else 0)
    return re-le
def vline(k,x0,x1,y0,y1,step=1,name=''):
    """near-vertical line: per row find darkest x in [x0,x1)"""
    lab=Lab(k); L=lab[:,:,0]; img=hl.load(k)
    rows=[]
    for y in range(y0,y1,step):
        seg=L[y,x0:x1]
        i=int(seg.argmin()); xc=x0+i
        bg=np.median(np.r_[L[y,max(xc-9,0):xc-4],L[y,xc+5:xc+10]])
        prof=np.clip(bg-L[y,xc-6:xc+7],0,None)
        w=fwhm(prof); d=bg-L[y,xc]
        rows.append((y,xc,round(w,2),round(d*100/255,1),img[y,xc].tolist(),round(bg*100/255,1)))
    return rows
def hline(k,x0,x1,y0,y1,step=1):
    lab=Lab(k); L=lab[:,:,0]; img=hl.load(k)
    rows=[]
    for x in range(x0,x1,step):
        seg=L[y0:y1,x]; i=int(seg.argmin()); yc=y0+i
        bg=np.median(np.r_[L[max(yc-9,0):yc-4,x],L[yc+5:yc+10,x]])
        prof=np.clip(bg-L[yc-6:yc+7,x],0,None)
        rows.append((x,yc,round(fwhm(prof),2),round((bg-L[yc,x])*100/255,1),img[yc,x].tolist(),round(bg*100/255,1)))
    return rows
