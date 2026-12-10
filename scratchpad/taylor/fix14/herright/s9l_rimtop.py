# s9l: front thigh rim band, rows 1228-1252 (both images): s8c rebuilt the rim from y 1240 with a 10-row ramp, so
# the rows just above kept the old rim with a 1-px white streak (x 969, y 1236-1244) and the ramp rows got a fuzzy,
# staggered inner edge. Here those rows are rebuilt: one flat rim colour per row (interpolated between the clean rows
# 1222-1226 and 1250-1256), a crisp 1-px step to the skin on a boundary interpolated between the clean rows, and the
# outline's own AA pixel kept.
import sys; sys.path.insert(0,'tools')
from lib14 import *
def edge(I,y):
    L=lum(I); S=sat(I)
    for x in range(958,972):
        if S[y,x]<30 and L[y,x]>170:           # first rim pixel
            # sub-pixel: the previous pixel's rim share from its saturation (skin ~92, rim ~6)
            s=S[y,x-1]; f=np.clip((92-s)/86.0,0,1)
            return x-f
    return None
def fix(I,ya=1226):
    O=I.copy(); L=lum(I)
    yb=1252
    ea,eb=edge(I,ya),edge(I,yb)
    rima=np.median(np.concatenate([I[y,int(np.ceil(edge(I,y)))+1:int(np.ceil(edge(I,y)))+6] for y in range(ya-4,ya+1)]),0)
    rimb=np.median(np.concatenate([I[y,int(np.ceil(edge(I,y)))+1:int(np.ceil(edge(I,y)))+6] for y in range(1250,1257)]),0)
    print('edges',ea,eb,'rim',rima,rimb)
    for y in range(ya+1,yb):
        w=(y-ya)/(yb-ya); xb=ea*(1-w)+eb*w; rim=rima*(1-w)+rimb*w
        xl=next(x for x in range(968,985) if L[y,x]<150)          # the outline's inner AA pixel
        skin=I[y,int(np.floor(xb))-6]
        S=sat(I)
        for x in range(int(np.floor(xb))-5,int(np.floor(xb))-1):  # old rim remnants smeared into the skin edge
            if S[y,x]<85: O[y,x]=skin
        for x in range(int(np.floor(xb))-2,xl):
            f=np.clip(x+1-xb,0,1)                                # rim share of this pixel
            sk=I[y,x] if x<int(np.floor(xb))-1 else skin
            if x<int(np.floor(xb))-1: continue                    # untouched skin
            O[y,x]=f*rim+(1-f)*sk
    return O
for nm in 'CB':
    I=load('w/s9k_%s.png'%nm); O=fix(I,1205 if nm=='C' else 1226)   # clothed: from just under the cuff; save(O,'w/s9l_%s.png'%nm)
    print(nm,'changed',(np.abs(O-I).max(-1)>1).sum())
