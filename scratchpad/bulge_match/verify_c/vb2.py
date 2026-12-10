import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def L(p,mir=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return a[:,::-1].copy() if mir else a
lum=lambda a: a@np.array([0.299,0.587,0.114])
hl0=L(R+'fly_closed/final/clothed_hisleft.png'); hl1=L(R+'bulge_match/final/clothed_hisleft.png')
hr=L(R+'fly_closed/final/clothed_hisright.png',True)
S=np.zeros_like(hr); S[:,:-5]=hr[:,5:]   # S(x,y)=hr_m(x+5,y)
E=np.load('bulge_edges.npz'); rows=E['rows']; eA=dict(hl0=E['hl0A'],hl1=E['hl1A'],hrm=E['hrmA'])
e=lambda k,y: eA[k][y-rows[0]]
l1=lum(hl1); lS=lum(S); l0=lum(hl0)
# 1b rows 1291-1302
print('1b rows 1288-1304 new edge / hl0 edge / S edge / step')
prev=None
for y in range(1288,1305):
    v=e('hl1',y); print(y, round(v,2), round(e('hl0',y),2), round(e('hrm',y)-5,2), None if prev is None else round(v-prev,2)); prev=v
# back limit B(y)
def B(y):
    if y<=1214: return 712
    if y<=1244: return 712+(701-712)*(y-1214)/30
    return 701
# 3 shading
def patch(l,ek,shift,y0,y1,d0,d1,toB=False):
    v=[]
    for y in range(y0,y1+1):
        ex=e(ek,y)+shift
        x0=int(np.ceil(ex+d0)); x1=int(np.floor((B(y)-2) if toB else ex+d1))
        if x1>=x0: v+=list(l[y,x0:x1+1])
    return np.mean(v), len(v)
# his-right reference in its own frame: hr_m with its own edge, and B shifted +5
lr=lum(hr)
def patchR(y0,y1,d0,d1,toB=False):
    v=[]
    for y in range(y0,y1+1):
        ex=e('hrm',y); x0=int(np.ceil(ex+d0)); x1=int(np.floor((B(y)+5-2) if toB else ex+d1))
        if x1>=x0: v+=list(lr[y,x0:x1+1])
    return np.mean(v)
print('3a upper 1193-1251 depth2-8: new %.1f (n %d) hr %.1f'%(*patch(l1,'hl1',0,1193,1251,2,8),patchR(1193,1251,2,8)))
print('3b lower 1252-1293 depth2-8: new %.1f (n %d) hr %.1f'%(*patch(l1,'hl1',0,1252,1293,2,8),patchR(1252,1293,2,8)))
print('3c lower 1252-1293 depth8-B-2: new %.1f (n %d) hr %.1f'%(*patch(l1,'hl1',0,1252,1293,8,0,True),patchR(1252,1293,8,0,True)))
# transplant fidelity: inside mask core, new - S
m=np.asarray(Image.open(R+'bulge_match/check/bulge_mask_hisleft.png'))>127
core=ndi.binary_erosion(m,iterations=3)
for y0,y1 in [(1193,1251),(1252,1290)]:
    mm=core.copy(); mm[:y0]=0; mm[y1+1:]=0
    # only figure pixels (behind edge)
    xs=np.arange(1664)[None,:]; ed=np.array([e('hl1',y) if rows[0]<=y<=rows[-1] else 1e9 for y in range(2496)])[:,None]
    mm&= xs>ed+1
    d=(hl1-S)[mm]; print('new - S, rows',y0,y1,'n',mm.sum(),'mean RGB',d.mean(0).round(2),'max|d|',np.abs(d).max())
# 3e stitch: light ridge tracking
def ridges(l,y,xa,xb):
    r=ndi.gaussian_filter1d(l[y],0.8); out=[]
    for x in range(xa,xb):
        if r[x]>r[x-1] and r[x]>=r[x+1]:
            prom=r[x]-max(r[x-3:x].min(), r[x+1:x+4].min())
            if prom>=4: out.append(x)
    return out
for nm,l,ek,sh in [('hl new',l1,'hl1',0),('S(hr m-5)',lS,'hrm',-5),('hl old',l0,'hl0',0)]:
    # tracks starting at the three stitch x near 684,690,694 at row 1185
    last={}
    for x0 in (684,690,694):
        x=x0; yl=None
        for y in range(1180,1320):
            rr=ridges(l,y,676,712)
            c=[q for q in rr if abs(q-x)<=1]
            if not c: 
                # allow a single-row gap
                rr2=ridges(l,y+1,676,712); c2=[q for q in rr2 if abs(q-x)<=2]
                if not c2: break
                continue
            x=c[0]; yl=y
        last[x0]=(yl,x)
    print('3e stitch track ends',nm,last)
# 4 outline
print('4 outline per row (min luma, width<40) for rows 1180-1302, flagged')
bad=[]
mins=[];widths=[]
for y in range(1180,1303):
    ex=e('hl1',y); x0=int(np.floor(ex))-3
    seg=l1[y,x0:x0+14]; mn=seg.min(); mins.append(mn)
    # width: contiguous run <40 starting at the first px <40
    w=0; started=False
    for v in l1[y,x0:x0+20]:
        if v<40: w+=1; started=True
        elif started: break
    widths.append(w)
    if mn>14 or not (3<=w<=5): bad.append((y,round(mn,1),w))
print(' min luma: max %.1f mean %.1f; rows failing (y,min,width):'%(max(mins),np.mean(mins)),bad)
# same on his-right mirrored rows 1180-1292
badr=[]
for y in range(1180,1293):
    ex=e('hrm',y); x0=int(np.floor(ex))-3
    seg=lr[y,x0:x0+14]; mn=seg.min()
    w=0; started=False
    for v in lr[y,x0:x0+20]:
        if v<40: w+=1; started=True
        elif started: break
    if mn>14 or not (3<=w<=5): badr.append((y,round(mn,1),w))
print(' his-right same rows failing:',badr)
