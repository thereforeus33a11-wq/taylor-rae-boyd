import sys, glob, json, numpy as np, cv2
from PIL import Image
sys.path.insert(0,'.')
from freck import analyze
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def signed(src,box,dots,thr,med=9,closek=15):
    x0,y0,x1,y1=box
    pil=Image.open(glob.glob(U+src+'*')[0]).convert('RGB').crop(box)
    bg=cv2.medianBlur(np.asarray(pil),25).astype(np.float32)
    r,g,b=bg[...,0],bg[...,1],bg[...,2]; L=0.2126*r+0.7152*g+0.0722*b
    skin=(r>g+15)&(g>b+10)&(L>110)&(r>160)
    red=(r-g)/np.maximum(r,1)
    pale=(skin&(red<thr)).astype(np.uint8)
    pale=cv2.morphologyEx(pale,cv2.MORPH_OPEN,np.ones((closek,closek),np.uint8))
    tan=(skin&(red>=thr)).astype(np.uint8)
    tan=cv2.morphologyEx(tan,cv2.MORPH_OPEN,np.ones((closek,closek),np.uint8))
    dp=cv2.distanceTransform(1-pale,cv2.DIST_L2,5)  # distance to pale
    dt=cv2.distanceTransform(1-tan,cv2.DIST_L2,5)   # distance to tan
    for d in dots:
        cx,cy=int(d['x']-x0),int(d['y']-y0)
        d['sd']= -float(dt[cy,cx]) if pale[cy,cx] else float(dp[cy,cx])
    return dots,pale,tan
if __name__=='__main__':
    src=sys.argv[1]; box=tuple(map(int,sys.argv[2:6])); out=sys.argv[6]; kw=json.loads(sys.argv[7]) if len(sys.argv)>7 else {}
    thr=kw.get('thr_pale',0.235)
    dots,s=analyze(src,box,out=out,**kw)
    dots,pale,tan=signed(src,box,dots,thr)
    print('n',len(dots),'median d',np.median([d['d'] for d in dots]))
    sd=np.array([d['sd'] for d in dots])
    # area per signed distance bin
    dp=cv2.distanceTransform(1-pale,cv2.DIST_L2,5); dt=cv2.distanceTransform(1-tan,cv2.DIST_L2,5)
    sdmap=np.where(pale>0,-dt,dp); valid=(pale>0)|(tan>0)
    for k in range(-200,240,20):
        area=((sdmap>=k)&(sdmap<k+20)&valid).sum(); cnt=((sd>=k)&(sd<k+20)).sum()
        if area>500: print(f"signed dist from tan line [{k},{k+20}) px  (neg=pale side): dots {cnt:3d} area {area:6d} per50x50 {cnt/area*2500:.2f}")
    json.dump(dots,open(out.replace('.png','.json'),'w'))
