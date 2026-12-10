import glob, numpy as np, cv2, sys
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def load(n):
    im=cv2.imread(glob.glob(U+n+'*')[0],cv2.IMREAD_COLOR); return cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
c,pn=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); s0,s1=float(sys.argv[7]),float(sys.argv[8])
pg=load(pn)[y0:y1,x0:x1]; t0=load(c)
# use central part of the closeup to avoid borders
h,w=t0.shape; t0=t0[int(h*.1):int(h*.9),int(w*.1):int(w*.9)]
best=None
for s in np.arange(s0,s1,0.005):
    t=cv2.resize(t0,None,fx=s*0.5,fy=s*0.5,interpolation=cv2.INTER_AREA)
    g=cv2.resize(pg,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
    if t.shape[0]>g.shape[0] or t.shape[1]>g.shape[1]: continue
    r=cv2.matchTemplate(g,t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
    if best is None or mx>best[0]: best=(mx,s,loc)
mx,s,loc=best
ox=x0+loc[0]*2-int(w*.1)*s; oy=y0+loc[1]*2-int(h*.1)*s
print(f"{c} in {pn}: score {mx:.3f} factor {s:.3f} (closeup px -> page px); closeup (0,0) at page ({ox:.0f},{oy:.0f})")
