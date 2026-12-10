"""master step 34 (clothed): the bangs' outer outline under the visor brim (y 210-276) was a 1.6-2.6 px hard-edged,
stair-stepped line (v14a HL; HR v14a had redrawn it at ~3.2). Redraw it crisp on a smoothed centreline at the bare
image's weight, fading into the existing line below."""
from common import *
from tools15 import draw_stroke
from scipy.ndimage import gaussian_filter1d
c=load('w/m29_c.png').astype(np.float32); L=lum(c)
ys=np.arange(209,281); cx=[]
for y in ys:
    r=L[y,660:716]; idx=np.where(r<120)[0]; x0=idx[0]
    j=x0
    while j+1<len(r) and r[j+1]<120: j+=1
    seg=np.arange(max(x0-1,0),j+2); w=np.clip((200-r[seg])/190,0,1)
    cx.append(660+(seg*w).sum()/w.sum())
cx=np.array(cx); cs=gaussian_filter1d(cx,3,mode='nearest')
print(np.round(np.c_[ys,cx,cs][::6],2).tolist())
Q=[(float(x),float(y)) for x,y in zip(cs,ys)]
# clear the background side of the old line
bg=np.median(c[215:260,670:676].reshape(-1,3),0)
for y,xc in zip(ys,cs):
    if y<211: continue
    for x in range(int(xc)-6,int(np.floor(xc-1.2))+1):
        c[y,x]=bg
T=lambda t: 209+t*(280-209)
def hw(t):
    y=T(t)
    if y<=236: return 1.55
    if y<=252: return 1.55-(y-236)/16*0.15
    return max(1.4-(y-252)/20*0.5,0.85)
def al(t):
    y=T(t); return float(np.clip((280-y)/10,0,1))
out=draw_stroke(c,Q,hw,lambda t:INK,al)
save(out,'w/m34_c.png')
