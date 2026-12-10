"""Measure our front chest (v14 and v16) the same way as the originals studies.
Front frame 1696x2528, midline x=800 (mirror-symmetric chest), HH 331 (crown 79, chin 410 +-4), NS 182."""
import numpy as np, json
from PIL import Image
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
FILES={'v14_clothed':'fix14/front/clothed_v14.png','v14_bare':'fix14/front/bare_v14.png',
       'v16_clothed':'fix16/chest/clothed_v16chest_shade0.png','v16_bare':'fix16/chest/bare_v16chest.png'}
def load(k): return np.array(Image.open(P+FILES[k]).convert('RGB')).astype(float)
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
NIP={'R':(709,579),'L':(891,579)}; MID=800
def hem_trace(a, x0=628, x1=973, ylo=590, yhi=668):
    L=luma(a); R,G,B=a[...,0],a[...,1],a[...,2]
    red=(R>95)&(R>2.5*G)&(B<75)
    out={}
    for x in range(x0,x1):
        idx=np.where(red[ylo:yhi,x])[0]
        if len(idx)<3: continue
        runs=np.split(idx, np.where(np.diff(idx)>1)[0]+1)
        run=max(runs,key=len)
        if len(run)<3: continue
        t,b=run[0]+ylo, run[-1]+ylo
        y=t-1
        while L[y,x]<150 and y>t-6: y-=1
        top=y+1
        y=b+1
        while L[y,x]<150 and y<b+6: y+=1
        bot=y-1
        # sub-pixel edge: add coverage of the boundary pixel
        out[x]=dict(red_top=int(t),red_bot=int(b),top=int(top),bot=int(bot),red_rows=int(b-t+1))
    return out
def under_trace(a, hem, x0=628, x1=973, yhi=675, thr=125, ybase=600):
    L=luma(a); out={}
    for x in range(x0,x1):
        ys=hem[x]['bot']+2 if x in hem else ybase
        seg=L[ys:yhi,x]
        i=int(np.argmin(seg))
        if seg[i]<thr: out[x]=dict(y=int(ys+i),L=round(float(seg[i]),1),rgb=[int(v) for v in a[ys+i,x]])
    return out
def fwhm_vertical(a,x,y,half=6):
    """ink width along a column around y: count of rows darker than midway between ink min and local skin."""
    L=luma(a)[y-half:y+half+1,x]
    mn=L.min(); bg=np.median(np.r_[L[:3],L[-3:]])
    thr=(mn+bg)/2
    return int((L<thr).sum()), round(float(mn),1), round(float(bg),1)
res={'meta':dict(frame='front 1696x2528, midline x 800, image-left breast = her right',HH=331,HH_note='crown 79 (top ink of skull arc, ahoge excluded), chin 410 +-4 (fix16 MEASURE; my eye check 405-410); canonical 333',NS=182,nipples=NIP)}
for k in FILES:
    a=load(k); L=luma(a)
    r={}
    if 'clothed' in k:
        h=hem_trace(a); u=under_trace(a,h)
        r['hem']={str(x):v for x,v in h.items()}
        r['under']={str(x):v for x,v in u.items()}
    else:
        u=under_trace(a,{},ybase=625,thr=110)
        r['under']={str(x):v for x,v in u.items()}
    res[k]=r
json.dump(res,open('work/front_traces.json','w'))
# print summary
for k in FILES:
    r=res[k]; print('==',k)
    if 'hem' in r:
        h={int(x):v for x,v in r['hem'].items()}
        for x in [636,640,645,650,655,660,665,669,670,675,680,690,700,709,720,730,740,750,760,770,780,790,800]:
            print(' hem',x,h.get(x))
    u={int(x):v for x,v in r['under'].items()}
    xs=sorted(u)
    print(' under x-range', xs[0] if xs else None, xs[-1] if xs else None)
    for x in range(640,805,4):
        if x in u: print(' u',x,u[x]['y'],u[x]['L'],u[x]['rgb'])
