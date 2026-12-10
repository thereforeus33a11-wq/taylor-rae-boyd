import sys
from lib import *
src,dst=sys.argv[1],sys.argv[2]
a=load(src).astype(float); o=a.copy(); L=lum(a)
R,G,B=a[...,0],a[...,1],a[...,2]
INK=np.array([14,8,10.])
def skinlike(p): return p[0]>=0xA0 and p[1]<0.75*p[0] and (p[0]-p[2])>50
# ---------- image-right: pale wedge beside the cuff end ----------
WED=h2r('#E0AF8C'); RIM=h2r('#B5C1CD')
def yedge(x): return 1139.5-0.24*(x-1006)
box=(1008,1104,1040,1142)
def xl(y): return 1021-0.28*(y-1112)
poly=[(xl(1104)-0.5,1104),(1036,1104),(1036,yedge(1036)),(1013.9,1137.6)]
al=poly_alpha([poly],box)
for y in range(1109,1142):
    for x in range(1012,1036):
        ai=al[y-box[1],x-box[0]]
        if ai<=0.003: continue
        p=a[y,x]
        if L[y,x]<45: continue
        bl=p[2]-p[0]
        if p[2]>p[0] and L[y,x]<120: continue      # denim / dark rim shadow
        if skinlike(p) and L[y,x]>=150:
            o[y,x]=ai*WED+(1-ai)*p
        elif bl>-60 and L[y,x]>=120:
            # skin/rim boundary pixel or rim pixel: skin share s from blueness
            s=np.clip((25-bl)/127.0,0,1)
            if s<0.15: continue
            o[y,x]=p+ai*s*(WED-h2r('#E2957C'))
        else:
            # ink AA (cuff end / denim edge): keep ink share, swap skin share
            t=np.clip((170-L[y,x])/(170-14),0,1)
            o[y,x]=t*INK+(1-t)*(ai*WED+(1-ai)*h2r('#E2957C'))
# ---------- image-right: remove the lit block seam under the wedge ----------
prof=np.median(a[1151:1154,1008:1034],axis=0)   # horizontal light->shade profile below the seam
for y in range(1134,1151):
    for x in range(1012,1034):
        if L[y,x]<60: continue
        if x<1015 and y<1140: continue
        p=a[y,x]
        if not skinlike(p): continue
        # coverage of area below the wedge edge
        cov=float(np.clip(y+0.5-yedge(x)+0.5,0,1))
        if cov<=0: continue
        tgt=prof[x-1008]
        o[y,x]=cov*tgt+(1-cov)*o[y,x]
# ---------- rims under the cuff ends (both sides) ----------
def fix_rim(side,y0,y1,xa,xb,ytop,top_col,norm_col,ramp=15):
    zone=np.zeros(a.shape[:2],bool)
    for y in range(y0,y1+1):
        xsr=range(xa,xb+1)
        if side=='R':   # skin on the left, ink on the right
            xs=max([x for x in xsr if skinlike(a[y,x]) and L[y,x]>100] or [xa])
            xi=min([x for x in xsr if x>xs and L[y,x]<60] or [xb])
            lo,hi=xs+3,xi-2; zl,zh=xs+1,xi-1
        else:           # ink on the left, skin on the right
            xi=max([x for x in xsr if L[y,x]<60 and x<xb-4] or [xa])
            xs=min([x for x in xsr if x>xi and skinlike(a[y,x]) and L[y,x]>100] or [xb])
            lo,hi=xi+2,xs-2; zl,zh=xi+1,xs-1
        f=np.clip((y-ytop)/float(ramp),0,1)
        body=top_col*(1-f)+norm_col*f
        for x in range(lo,hi+1):
            p=a[y,x]
            if p[2]>=p[0]-5 and 95<=L[y,x]<=150:
                o[y,x]=body
            elif p[2]>=p[0]-5 and 150<L[y,x]<=200 and y<ytop+ramp:
                o[y,x]=body
        for x in range(zl,zh+1): zone[y,x]=True
    src2=o.copy()
    ys,xs_=np.nonzero(zone)
    for y,x in zip(ys,xs_):
        col=src2[max(y-4,y0):min(y+5,y1+1),x]
        med=np.median(col,axis=0)
        if np.abs(lum(src2[y,x])-lum(med))>20: o[y,x]=med
fix_rim('R',1111,1215,1028,1052,1111,h2r('#8E9CB0'),h2r('#AFB3BE'))
fix_rim('L',1149,1215,556,580,1149,h2r('#8E9CB0'),h2r('#ABADB8'))
# ink-side AA pixel of the image-left rim was mixed against the dark slate: re-mix against the new body
for y in range(1160,1216):
    xi=max([x for x in range(556,576) if L[y,x]<60 and x<572])
    p=a[y,xi+1]
    if p[2]>=p[0]-5 and 60<=L[y,xi+1]<140:
        t=np.clip((118-L[y,xi+1])/106.0,0,1)
        o[y,xi+1]=t*INK+(1-t)*h2r('#9AB2BF')
save(o,dst)
