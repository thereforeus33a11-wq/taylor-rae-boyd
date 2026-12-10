import sys, glob, json, numpy as np, cv2
from PIL import Image, ImageFilter
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def analyze(src,box,bgmed=25,drop=18,maxarea=600,thr_pale=0.235,out=None,mask_poly=None,denim_dist=True,binw=20,minarea=2):
    x0,y0,x1,y1=box
    pil=Image.open(glob.glob(U+src+'*')[0]).convert('RGB').crop(box)
    raw=np.asarray(pil).astype(np.float32)
    bg=cv2.medianBlur(np.asarray(pil),bgmed if bgmed%2 else bgmed+1).astype(np.float32)
    def lum(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
    L=lum(raw); Lb=lum(bg)
    r,g,b=bg[...,0],bg[...,1],bg[...,2]
    skin=(r>g+15)&(g>b+10)&(Lb>110)&(r>160)
    if mask_poly is not None:
        mp=np.zeros(L.shape,np.uint8); cv2.fillPoly(mp,[np.array(mask_poly,np.int32)-[x0,y0]],1); skin&=mp.astype(bool)
    # erode skin to stay off outlines
    skin_e=cv2.erode(skin.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    dark=(Lb-L>drop)&skin_e
    n,lab,stats,cent=cv2.connectedComponentsWithStats(dark.astype(np.uint8),8)
    red=(r-g)/np.maximum(r,1)
    denim=(b>r)&(b>g)
    dist=cv2.distanceTransform((~denim).astype(np.uint8),cv2.DIST_L2,5) if denim_dist else None
    dots=[]
    for i in range(1,n):
        x,y,w,h,a=stats[i]
        if a<minarea or a>maxarea: continue
        if max(w,h)>3.5*np.sqrt(a)+3: continue   # elongated -> line
        cx,cy=cent[i]
        pix=raw[lab==i]
        Lp=L[lab==i]
        core=pix[np.argsort(Lp)[:max(1,len(Lp)//4)]].mean(0)
        dots.append(dict(x=float(cx+x0),y=float(cy+y0),area=int(a),d=float(2*np.sqrt(a/np.pi)),w=int(w),h=int(h),
            core='#%02X%02X%02X'%tuple(core.astype(int)),mean='#%02X%02X%02X'%tuple(pix.mean(0).astype(int)),
            drop=float(Lb[lab==i].mean()-Lp.mean()),
            on_pale=bool(red[int(cy),int(cx)]<thr_pale),
            bgcol='#%02X%02X%02X'%tuple(bg[int(cy),int(cx)].astype(int)),
            hemdist=float(dist[int(cy),int(cx)]) if dist is not None else None))
    if out:
        vis=np.asarray(pil).copy()
        for d in dots:
            cv2.circle(vis,(int(d['x']-x0),int(d['y']-y0)),max(3,int(d['d'])),(0,255,0) if d['on_pale'] else (255,0,255),1)
        Image.fromarray(vis).save(out)
    # stats
    ds=np.array([d['d'] for d in dots]) if dots else np.array([0])
    skin_area=skin_e.sum()
    summary=dict(n=len(dots),skin_area_px=int(skin_area),d_median=float(np.median(ds)),d_p10=float(np.percentile(ds,10)),d_p90=float(np.percentile(ds,90)),d_max=float(ds.max()),
                 n_on_pale=sum(d['on_pale'] for d in dots))
    # density by hem distance
    if dist is not None:
        bins={}
        dd=dist*skin_e
        for k in range(0,400,binw):
            area=((dist>=k)&(dist<k+binw)&skin_e).sum()
            cnt=sum(1 for d in dots if k<=d['hemdist']<k+binw)
            if area>0: bins[k]=(cnt,int(area),round(cnt/area*2500,2))
        summary['by_hemdist(per 50x50)']=bins
    return dots,summary
if __name__=='__main__':
    src=sys.argv[1]; box=tuple(map(int,sys.argv[2:6])); out=sys.argv[6]
    kw=json.loads(sys.argv[7]) if len(sys.argv)>7 else {}
    dots,s=analyze(src,box,out=out,**kw)
    print(json.dumps(s,indent=0))
    json.dump(dots,open(out.replace('.png','.json'),'w'))
    cores=[d['core'] for d in dots]
    import collections
    arr=np.array([[int(c[1:3],16),int(c[3:5],16),int(c[5:7],16)] for c in cores])
    if len(arr):
        Lc=0.2126*arr[:,0]+0.7152*arr[:,1]+0.0722*arr[:,2]
        o=np.argsort(Lc)
        for q in [0,10,25,50,75,90,100]:
            i=o[min(len(o)-1,int(q/100*(len(o)-1)))]; print('core pct',q,cores[i],arr[i])
