# s9f: line tips. (1) Ahoge tip: in the clothed image the single tip stroke broke at y 69 and left a detached
# grey blob (742-743,70); in both images the last px carried a light-grey dotted fringe. The tip (y>=63) is redrawn
# in both images as one tapered stroke on the measured centre line, ending where v12/bare end it (741.3,73.6).
# (2) Under-chin strands: the outer strand ends in a detached dark dot (875-876,480-481) and, in the bare, a faint
# grey ghost stroke runs above the inner strand (883-885,425-433). Tip re-tapered, ghost repainted with background.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import stroke
BG=np.array([201,201,202],np.float32)
C=load('w/s9e_C.png'); B=load('w/s9e_B.png')
def ahoge(I):
    L=lum(I)
    ys=np.arange(58,74); cs=[]
    for y in ys:
        r=np.clip(201-L[y,736:756],0,None); r=np.where(r>25,r,0); cs.append(736+(r*np.arange(20)).sum()/r.sum())
    p=np.polyfit(ys,cs,2)
    yy=np.linspace(61.0,73.8,40); xx=np.polyval(p,yy)
    t=(yy-61.0)/(73.8-61.0); w=2.45*(1-t)**0.85+0.05
    a=stroke(np.stack([xx+0.5,yy+0.5],1),w)                       # pixel centres at +0.5
    ink=I[62,747].copy()
    O=I.copy()
    for y in range(62,78):
        fy=np.clip((y-62)/2.0,0,1)                                 # blend in over rows 62-64
        for x in range(734,752):
            new=BG*(1-a[y,x])+ink*a[y,x]
            O[y,x]=fy*new+(1-fy)*I[y,x]
    return O,p
Bt,p=ahoge(B)
# the clothed tip = the bare's (the hair is identical in both); copy the redrawn block
Ct=C.copy(); Ct[56:80,732:756]=Bt[56:80,732:756]
print('ahoge centre fit',p, 'block C vs B max diff above 62:',np.abs(C[56:62,732:756]-B[56:62,732:756]).max())
def chin(I):
    # the strand fades leftward (x 885 -> 877) and then ends in a dark dot at x 875-876: continue the fade instead
    O=I.copy()
    ref=I[478:484,877].copy()                                     # last clean column of the taper
    for x,k in [(876,0.55),(875,0.25),(874,0.0),(873,0.0)]:
        sh=0.35*(877-x)                                            # the strand descends ~1 row per 3 columns
        col=np.stack([np.interp(np.arange(478,484)-sh,np.arange(478,484),ref[:,c]) for c in range(3)],1)
        O[478:484,x]=BG+(col-BG)*k
    O[478,876]=BG                                                  # lone speck above the tip
    return O
Ct=chin(Ct); Bt=chin(Bt)
save(Ct,'w/s9f_C.png'); save(Bt,'w/s9f_B.png')
