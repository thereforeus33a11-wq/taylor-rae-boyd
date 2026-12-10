import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
def lum(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return a, a@[0.299,0.587,0.114]
def contour(p,side,y0,y1,xr):
    a,l=lum(p)
    out={}
    for y in range(y0,y1):
        row=l[y,xr[0]:xr[1]]
        fg=row<110  # dark tee/outline or skin? skin is lum ~ 180-200; use bg test
        r,g,b=a[y,xr[0]:xr[1],0],a[y,xr[0]:xr[1],1],a[y,xr[0]:xr[1],2]
        bg=(row>140)&(np.abs(r-b)<14)&(np.abs(r-g)<14)
        nb=~bg
        idx=np.nonzero(nb)[0]
        if len(idx)==0: continue
        if side=='left':
            # first non-bg run of >=4 from left
            for i in idx:
                if nb[i:i+4].all(): out[y]=xr[0]+i; break
        else:
            for i in idx[::-1]:
                if i>=3 and nb[i-3:i+1].all(): out[y]=xr[0]+i; break
    return out
for v,side,y0,y1,xr in [('hisleft','left',540,880,(560,900)),('hisright','right',530,860,(800,1120))]:
    cb=contour(O+f'clothed_{v}.png',side,y0,y1,xr); ca=contour(F+f'clothed_{v}.png',side,y0,y1,xr)
    print(v)
    for y in range(y0,y1,10):
        print(y, cb.get(y), ca.get(y))
    np.save(f'contour_{v}.npy',np.array([[y,cb.get(y,-1),ca.get(y,-1)] for y in range(y0,y1)]))
