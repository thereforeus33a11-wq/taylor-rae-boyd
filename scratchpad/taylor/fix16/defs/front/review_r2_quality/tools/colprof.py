"""colprof.py KIND axis(x|y) a0 a1 c0 c1 [step]
For each position along the axis (x columns if axis=x, rows if y), take the profile across c0..c1,
background = local max-filter (closing) ~ skin, darkness = bg_luma - luma. Report minima (all local minima with darkness>6),
centre (subpixel centroid), peak darkness, FWHM, for v14 and v16."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
k,ax=sys.argv[1],sys.argv[2]; a0,a1,c0,c1=map(int,sys.argv[3:7]); st=int(sys.argv[7]) if len(sys.argv)>7 else 1
def lum(p):
    a=np.array(Image.open(p).convert('RGB')).astype(float); return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2], a
lb,ab=lum(f'{T}/fix14/front/{k}_v14.png'); lc,ac=lum(f'{T}/fix16/defs/front/{k}_v16defs.png')
bgb=ndi.grey_closing(lb,size=(13,13))
def prof(L,a,i):
    if ax=='x': p=L[c0:c1,i]; bg=bgb[c0:c1,i]; rgb=a[c0:c1,i]
    else: p=L[i,c0:c1]; bg=bgb[i,c0:c1]; rgb=a[i,c0:c1]
    d=bg-p
    j=int(np.argmax(d)); pk=d[j]
    # minima
    mins=[c0+q for q in range(1,len(d)-1) if d[q]>=d[q-1] and d[q]>d[q+1] and d[q]>6]
    # fwhm
    if pk<4: return None
    h=pk/2; l=j
    while l>0 and d[l]>h: l-=1
    r=j
    while r<len(d)-1 and d[r]>h: r+=1
    fl = l + (h-d[l])/(d[l+1]-d[l]) if d[l+1]!=d[l] else l
    fr = r-1 + (d[r-1]-h)/(d[r-1]-d[r]) if d[r-1]!=d[r] else r
    w=np.clip(d,0,None); sel=slice(max(0,j-3),j+4); cen=c0+(np.arange(len(d))[sel]*w[sel]).sum()/max(w[sel].sum(),1e-6)
    return dict(c=round(cen,2),pk=round(pk,1),fw=round(fr-fl,2),mins=mins,core=tuple(int(v) for v in rgb[j]))
for i in range(a0,a1+1,st):
    pb=prof(lb,ab,i); pc=prof(lc,ac,i)
    f=lambda p: '-' if p is None else f"c{p['c']:7.2f} pk{p['pk']:6.1f} fw{p['fw']:5.2f} core{p['core']} m{p['mins']}"
    print(i,'| v14',f(pb),'| v16',f(pc))
