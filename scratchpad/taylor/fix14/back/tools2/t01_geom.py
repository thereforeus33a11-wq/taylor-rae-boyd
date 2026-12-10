# geometry of the butt: hem (leg opening) skin-side edges, crescent tan lines, waist tan line; symmetric targets
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from scipy.signal import savgol_filter
C=L('work/clothed_clean.png'); B=L('work/bare_clean.png')
c=828.5
r=gr(B); l=lum(C)
xsL=np.arange(600,809); xsR=np.arange(849,1058)
def hem_edges(xs):
    h=hem_line(C,list(xs)); e={}; 
    for x in xs:
        if x in h and h[x]['edge'] is not None: e[int(x)]=h[x]['edge']
    return e,h
eL,hL=hem_edges(xsL); eR,hR=hem_edges(xsR)
def tan_of(xs,h):
    t={}
    for x in xs:
        if x in h: 
            v=first_cross(r[:,x],0.75,int(h[x]['skin']),1262)
            if v is not None: t[int(x)]=v
    return t
tL=tan_of(xsL,hL); tR=tan_of(xsR,hR)
# waist tan line: pale top in bare (crossing g/r upward from tan to pale), between y 900..975
wl={}
for x in range(640,1020):
    v=first_cross(r[:,x],0.75,895,985,below=False)
    if v is not None: wl[x]=v
# waistband top edge in clothed: first ink row below the pale strip
wb={}
for x in range(640,1020):
    if x not in wl: continue
    y0=int(wl[x])+2
    col=l[y0:1000,x]; k=np.nonzero(col<90)[0]
    if len(k): wb[x]=y0+k[0]
json.dump({k:{int(a):float(b) for a,b in v.items()} for k,v in dict(eL=eL,eR=eR,tL=tL,tR=tR,wl=wl,wb=wb).items()},open('r2/geom_raw.json','w'))
def mir(d,x): 
    xm=2*c-x; a=int(np.floor(xm)); f=xm-a
    if a in d and a+1 in d: return d[a]*(1-f)+d[a+1]*f
    return d.get(int(round(xm)))
# print comparison
for x in range(600,809,8):
    print(x, 'e %.1f/%s'%(eL.get(x,np.nan), None if mir(eR,x) is None else round(mir(eR,x),1)), 't %.1f/%s'%(tL.get(x,np.nan), None if mir(tR,x) is None else round(mir(tR,x),1)))
for x in range(640,830,10):
    print('waist',x, round(wl.get(x,np.nan),1), mir(wl,x) and round(mir(wl,x),1), 'wb', wb.get(x), mir(wb,x), 'band', wb.get(x,np.nan)-wl.get(x,np.nan))
