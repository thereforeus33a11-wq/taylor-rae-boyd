# t06f: smooth the thumb side outlines left kinked by the t06 row compression (H2 thumbs).
# Each side outline is re-drawn row by row on a C1 Hermite centre line between two anchor rows that are
# measured on the existing line, with the same 2.0 px weight; the interior (incl. the inner rim light) is
# shifted with the line. The clothed thumbs get the same centre lines below the cuff (rows under the cuff corner).
import sys, numpy as np
sys.path.insert(0,sys.path[0])
from geo import L,S
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t06e.png'); C=L(D+'/stages2/C_t06e.png')
INK=np.array([2,0,0.]); BG=np.median(B[1203:1209,462:467].reshape(-1,3),0)
W=2.0
def lum(a): return a.mean(-1)
def centroid(l,y,xg,rad=3):
    x0=int(round(xg))-rad; xs=np.arange(x0,x0+2*rad+1); v=l[y,xs]
    w=np.clip((112-v)/112,0,1)
    if w.sum()<0.8: return np.nan
    return (w*xs).sum()/w.sum()
def track(l,y0,y1,xg,rad=3):
    out={}
    x=xg
    for y in range(y0,y1+1):
        c=centroid(l,y,x,rad); out[y]=c
        if not np.isnan(c): x=c
    return out
def hermite(ya,xa,ma,yb,xb,mb):
    h=yb-ya; ys=np.arange(ya,yb+1); t=(ys-ya)/h
    h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
    return dict(zip(ys,h00*xa+h10*ma*h+h01*xb+h11*mb*h))
def ov(a0,a1,b0,b1): return max(0.0,min(a1,b1)-max(a0,b0))
def redraw(img,sides,log,given=None,starts=None,protect=None):
    out=img.copy(); l=lum(img); tgts={}
    for (name,ya,yb,xg,sig,ma,mb,rad) in sides:
        tr=track(l,ya-4,yb+4,xg,rad)
        if given is None:
            assert not any(np.isnan(tr[y]) for y in range(ya-1,yb+2)), (name,tr)
            # anchors: the row above ya and the row below yb, slopes from the measured line (or given)
            xa=tr[ya-1]; xb=tr[yb+1]
            if ma is None: ma=(tr[ya-1]-tr[ya-4])/3
            if mb is None: mb=(tr[yb+4]-tr[yb+1])/3
            tgt=hermite(ya-1,xa,ma,yb+1,xb,mb)
            log.append('%s rows %d-%d anchors %.2f/%.2f slopes %.2f/%.2f, max move %.2f px'%(name,ya,yb,xa,xb,ma,mb,max(abs(tgt[y]-tr[y]) for y in range(ya,yb+1))))
        else:
            tgt=given[name]; ya=starts[name]
            tr=track(l,ya-1,yb+4,tgt[ya],2)
            assert not any(np.isnan(tr[y]) for y in range(ya,yb+1)), (name,tr)
            log.append('clothed %s rows %d-%d, max move %.2f px'%(name,ya,yb,max(abs(tgt[y]-tr[y]) for y in range(ya,yb+1))))
        tgts[name]=tgt
        for y in range(ya,yb+1):
            xn=tgt[y]; xo=tr[y]; s=(tgt[y+1]-tgt[y-1])/2; Wh=W*np.hypot(1,s)
            d=xn-xo
            outspan=max(Wh/2+1.5,abs(d)+Wh/2+1.6)
            xlo=int(np.floor(xn-(outspan if sig>0 else 7))); xhi=int(np.ceil(xn+(7 if sig>0 else outspan)))
            for x in range(xlo,xhi+1):
                t=sig*(x-xn)                      # >0 inside
                if t<0 and -t>outspan: continue
                if t>=7: continue
                if protect is not None and protect[y,x]: continue
                if t<0:
                    o=img[y,x]
                    if lum(o)<150 and abs(x-xo)>Wh/2+1.6: continue      # something else (not bg, not this line)
                cov=ov(x-.5,x+.5,xn-Wh/2,xn+Wh/2)
                # outside half-line is x<xn-Wh/2 for sig>0
                if sig>0: fo=ov(x-.5,x+.5,-1e9,xn-Wh/2); fi=ov(x-.5,x+.5,xn+Wh/2,1e9)
                else:     fo=ov(x-.5,x+.5,xn+Wh/2,1e9); fi=ov(x-.5,x+.5,-1e9,xn-Wh/2)
                wt=1.0 if t<=4 else max(0.0,(7-t)/3)
                src=x-d*wt
                if sig*(src-xo)<2.0: src=xo+sig*2.0
                i0=int(np.floor(src)); f=src-i0
                inc=img[y,i0]*(1-f)+img[y,i0+1]*f
                out[y,x]=cov*INK+fo*BG+fi*inc
    return out,tgts
SIDES=[  # name, first row, last row, x guess at first measured row (first row - 4), interior direction, top slope, bottom slope, search radius
    ('her-left thumb, gap side',1190,1204,468.5,+1,0.0,None,3),
    ('her-left thumb, body side',1190,1204,489.6,-1,None,None,3),
    ('her-right thumb, outer side',1189,1204,1171.5,+1,None,None,3),
    ('her-right thumb, gap side',1191,1206,1193.0,-1,-0.1,None,2),
]
log=[]
Bn,T=redraw(B,SIDES,log)
# clothed: same centre lines, from the first row under each cuff corner (the glove covers the rows above)
STARTS={'her-left thumb, gap side':1198,'her-left thumb, body side':1192,'her-right thumb, outer side':1198,'her-right thumb, gap side':1198}
GLOVE=C[...,2]>C[...,1]+2      # plum glove and cuff-edge pixels are never touched (skin and skin/ink mixes have g>b)
Cn,_=redraw(C,SIDES,log,given=T,starts=STARTS,protect=GLOVE)
# rows where the two images were pixel-identical before stay identical: they take the bare result
n=0
for (x0,x1) in ((455,500),(1160,1206)):
    same=(np.abs(B[1186:1218,x0:x1]-C[1186:1218,x0:x1]).max(-1)==0)
    blk=Cn[1186:1218,x0:x1]; blk[same]=Bn[1186:1218,x0:x1][same]; n+=int(same.sum())
log.append('clothed px shared with bare (identical before) set to the bare result: %d'%n)
# thumb tips: 3 faint anti-alias pixels under the her-left tip were missing in the clothed image; take the bare tips
for (x0,x1) in ((468,488),(1176,1196)):
    blk=Cn[1211:1218,x0:x1]; src=Bn[1211:1218,x0:x1]; m=np.abs(blk-src).max(-1)>0; blk[m]=src[m]
    log.append('clothed thumb-tip px set to bare: %d'%int(m.sum()))
print('\n'.join(log))
for (x0,x1) in ((455,500),(1160,1206)):
    a=np.abs(Bn[1201:1216,x0:x1]-Cn[1201:1216,x0:x1]).max(-1)
    print('thumb rows 1201-1215, bare vs clothed differing px:',int((a>0).sum()))
S(Bn,D+'/stages2/B_t06f.png'); S(Cn,D+'/stages2/C_t06f.png')
