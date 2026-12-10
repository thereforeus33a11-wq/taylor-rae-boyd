import cv2,sys,json; sys.path.insert(0,'../tools')
from common14 import *
from hands_warp import *
C,B=stage_load('s6b')
fit=json.load(open(ST+'/hands_fit.json'))
fc=load(D+'/../../fix13/front/clothed_v13.png'); fcf=np.ascontiguousarray(fc[:,::-1])
fb=load(D+'/../../fix13/front/bare_v13.png'); fbf=np.ascontiguousarray(fb[:,::-1])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def nonbg(img,tol=10): return np.abs(img-BG).max(2)>=tol
def smoothstep(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def edge_fit(img,ys,xref_fn):
    pts=[]; nb=nonbg(img,12)
    for y in ys:
        xr=int(round(xref_fn(y)))
        if not nb[y,xr]: continue
        l=xr
        while nb[y,l-1]: l-=1
        r=xr
        while nb[y,r+1]: r+=1
        pts.append((y,l,r))
    p=np.array(pts,float); out=[]
    for col in (1,2):
        cf=np.polyfit(p[:,0],p[:,col],1)
        for it in range(3):
            res=p[:,col]-np.polyval(cf,p[:,0]); ok=np.abs(res)<max(1.5,2.5*np.std(res))
            cf=np.polyfit(p[ok,0],p[ok,col],1)
        out.append(cf)
    return out
def tanskin(img):
    R=img[...,0]+1e-3; g=img[...,1]/R; l=lum(img)
    return (g>0.45)&(g<0.80)&(l>85)&(l<225)&(img[...,0]>img[...,2]+20)
def paleskin(img):
    R=img[...,0]+1e-3; return (img[...,1]/R>0.715)&(lum(img)>165)&(img[...,0]>img[...,2]+15)
def seam_scan(img,test_stop,xs,lb,rb,ystart,margin=5):
    """per column: first row (from ystart down) where the forearm stops being tan skin (test_stop true)"""
    pts=[]
    for x in xs:
        for y in range(ystart,ystart+140):
            L,R=np.polyval(lb,y),np.polyval(rb,y)
            if not (L+margin<x<R-margin): 
                if y>ystart+5: break
                continue
            if test_stop[y,x]: pts.append((x,y)); break
    return np.array(pts,float)
cfg={'L':dict(xref=lambda y:556.5-(y-880)*0.41, box=(340,975,584,1340), seed=(490,1100), seamC=(1051,457,0.565), seamB=(1055,458,0.57)),
     'R':dict(xref=lambda y:1106+(y-880)*0.40, box=(1076,975,1330,1340), seed=(1185,1100), seamC=(1081,1150,-0.40), seamB=(1077,1165,-0.27))}
C2=C.copy(); B2=B.copy(); info={}
for k,c in cfg.items():
    WC=warp_front(fcf,fit[k]); WB=warp_front(fbf,fit[k])
    lb,rb=edge_fit(B,range(955,1040),c['xref'])
    lf,rf=edge_fit(WB,range(955,1040),c['xref'])
    YS,YR=1095,1150   # full correction down to YS, released by YR
    mapx=xx.copy(); mapy=yy.copy()
    for y in range(940,YR+1):
        w=1.0 if y<=YS else 1-smoothstep((y-YS)/(YR-YS))
        Lf,Rf=np.polyval(lf,y),np.polyval(rf,y); Lb,Rb=np.polyval(lb,y),np.polyval(rb,y)
        Lt=Lf+w*(Lb-Lf); Rt=Rf+w*(Rb-Rf)
        mapx[y]=Lf+(xx[y]-Lt)*(Rf-Lf)/(Rt-Lt)
    rm=lambda im: cv2.remap(im,mapx,mapy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=tuple(float(v) for v in BG))
    WC2=rm(WC); WB2=rm(WB)
    for Wi in (WC2,WB2):
        nearbg=np.abs(Wi-np.array([201,201,201.])).max(2)<9
        Wi[nearbg]=BG
    # seams measured on the warped front (cuff top outline / wrist tan line), mapped through the x-remap
    sC=c['seamC']; sB=c['seamB']
    belowC=yy>=(sC[0]+(mapx-sC[1])*sC[2])-0.5
    belowB=yy>=(sB[0]+(mapx-sB[1])*sB[2])-0.5
    x0,y0,x1,y1=c['box']; rb_=box(x0,y0,x1,y1)
    # columns left/right of the forearm are entirely "below" (hand only)
    nb=(nonbg(WB2)|nonbg(WC2))&rb_&(yy>1000)
    n,lab=cv2.connectedComponents(nb.astype(np.uint8),connectivity=8)
    hand_new=lab==lab[c['seed'][1],c['seed'][0]]
    ob=(nonbg(B)|nonbg(C))&rb_&(yy>1000)
    n2,lab2=cv2.connectedComponents(ob.astype(np.uint8),connectivity=8)
    hand_old=lab2==lab2[c['seed'][1],c['seed'][0]]
    # forearm column test (between the back's edges, extended)
    Lrow=np.polyval(lb,yy); Rrow=np.polyval(rb,yy)
    inarm=(xx>=Lrow-4)&(xx<=Rrow+4)
    lowz=yy>1035
    for img,Wimg,out,below in [(B,WB2,B2,belowB),(C,WC2,C2,belowC)]:
        newpart=hand_new&(below|~inarm)&lowz
        oldpart=(hand_old|hand_new)&rb_&(below|~inarm)&lowz&~newpart
        out[newpart]=Wimg[newpart]
        out[oldpart]=BG
    # bare: tan forearm above the new tan line where the old image was still pale -> extend the back's tan
    oldglove=np.abs(C-B).max(2)>3
    gapB=inarm&~belowB&(yy>1000)&rb_&oldglove&paleskin(B)
    gapB=dil(gapB,2)&inarm&~belowB&~(lum(B)<90)&rb_&(yy>1000)&~isband(B)
    if gapB.any():
        src=inarm&~belowB&(yy>990)&(yy<1090)&tanskin(B)&~gapB&rb_&~dil(gapB,0)
        f,_w=smooth_field(B,src,4)
        ok=gapB&(_w>1e-3)
        B2[ok]=f[ok]
        print(k,'gapB',gapB.sum(),'filled',ok.sum())
    # ---- bridge the four wrist outlines from the back's forearm line to the front's hand line (bare) ----
    def band_measure(img,y,xc,side):
        # count band-like pixels inside the outline (side = outside direction)
        st=1 if side=='left' else -1   # step toward inside
        x=int(round(xc))+st*2; n=0; cols=[]
        while n<12 and (isband(img[y:y+1,x:x+1])[0,0] or (lum(img[y:y+1,x:x+1])[0,0]>150 and img[y,x,2]>img[y,x,0]-8 and lum(img[y:y+1,x:x+1])[0,0]>160)):
            cols.append(img[y,x].copy()); x+=st; n+=1
        return n,cols
    sBf=lambda x: sB[0]+(x-sB[1])*sB[2]
    for side,edgecf,off in [('left',lb,1.5),('right',rb,-1.5)]:
        xe=lambda y: np.polyval(edgecf,y)+off
        ys_seam=int(round(sBf(xe(1070))))
        ytop=1020; ybot=ys_seam+10
        bp=[];fp=[]
        for y in range(1000,ytop+1,5):
            r=ink_centre(B,y,xe(y),half=6)
            if r: bp.append((r[0],y))
        for y in range(ybot,ybot+21,5):
            r=ink_centre(WB2,y,xe(y),half=10)
            if r: fp.append((r[0],y))
        pts=bp+fp
        # band widths at both ends
        wb=np.median([band_measure(B,y,x,side)[0] for x,y in bp]) if bp else 0
        wf=np.median([band_measure(WB2,y,x,side)[0] for x,y in fp]) if fp else 0
        cols=[c for x,y in bp for c in band_measure(B,y,x,side)[1]]
        prof=np.array([[np.median([band_measure(B,y,x,side)[1][i][ch] for x,y in bp if len(band_measure(B,y,x,side)[1])>i]) for ch in range(3)] for i in range(max(1,int(wb)))],np.float32) if wb>=1 else np.array([[184,196,206]],np.float32)
        wfn=lambda y,wb=wb,wf=wf: (wb+(wf-wb)*smoothstep((y-ytop)/max(1,ybot-ytop)))-0.3
        print('PROF',k,side,prof.tolist(),[round(wfn(y),2) for y in (1020,1040,1060)])
        print(k,side,'bridge',ytop,ybot,'pts',[(round(a,1),b) for a,b in pts],'band',wb,wf)
        B2,_xp=bridge_outline(B2,pts,list(range(ytop,ybot+1)),side,width=3.0,band=(prof,wfn) if max(wb,wf)>=1 else None,clear_in=11)
    # clothed above the new cuff seam = the bare forearm (shared skin)
    upC=~belowC&(yy>995)&rb_&~(newpart_C if False else np.zeros((H,W),bool))
    upC&=~(hand_new&~inarm&belowC)
    C2[upC]=B2[upC]
    # shared skin on the hand: C takes B where the clothed and bare front agree
    same=(np.abs(WC2-WB2).max(2)<=3)
    same&=~dil(~same,1)
    sh=hand_new&belowC&same&rb_
    C2[sh]=B2[sh]
    np.save(ST+f'/hand_new_{k}.npy',hand_new)
    info[k]=dict(seamC=c['seamC'],seamB=c['seamB'],lb=lb.tolist(),rb=rb.tolist())
json.dump(info,open(ST+'/hands_seams.json','w'),indent=1)
print('B2 1040',[tuple(B2[1040,x].astype(int)) for x in range(1192,1204)])
if '--preview' in sys.argv:
    rows=[]
    for k,bx in [('L',(360,940,600,1330)),('R',(1080,940,1320,1330))]:
        x0,y0,x1,y1=bx
        rows.append(np.concatenate([C[y0:y1,x0:x1],C2[y0:y1,x0:x1],B[y0:y1,x0:x1],B2[y0:y1,x0:x1]],1))
    save(np.concatenate(rows,0),D+'/work/z_hands_s7.png')
