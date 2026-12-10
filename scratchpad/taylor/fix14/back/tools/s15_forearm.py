# s15: forearm rim bands above the gloves / wrists (both images).
# The hand rework left the outer rim band of both forearms thin, speckled and grey for the last ~40 px above the cuff.
# Rebuild it with the band's own cross-profile measured just above (rows where it is still the v13 band), along the
# traced outline, at sub-pixel offsets, so it runs at full width into the cuff (clothed) / to the tan line (bare).
# Ink and the cuff line's anti-aliasing are never touched; skin next to the band only gets its smudge pixels refilled.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s14')
yy,xx=np.mgrid[0:H,0:W]
def trace(img,ys,x0):
    xc=x0; out={}
    for y in ys:
        a=ink_centre(img,y,xc,5,thr=100)
        if a and a[1]<=8: xc=a[0]
        out[y]=xc
    return out
def rim_profile(img,ref,y0,y1,x_at_ref,skin_side,end_taper=None,fitrows=None):
    s=1 if skin_side=='right' else -1
    l=lum(img); out=img.copy()
    tr=trace(img,range(ref[0],y1+1),x_at_ref)
    ys=np.array([y for y in tr if (fitrows is None or fitrows(y))],float); xs=np.array([tr[int(y)] for y in ys])
    cf=np.polyfit(ys,xs,3); cx=lambda y: float(np.polyval(cf,y))
    print('outline fit resid %.2f'%np.abs(np.polyval(cf,ys)-xs).max())
    # profile from the reference rows
    bins=np.arange(0,12.01,0.25); acc=np.zeros((len(bins),3)); cnt=np.zeros(len(bins))
    for y in range(*ref):
        for k in range(-3,14):
            x=int(round(cx(y)))+s*k; d=(x-cx(y))*s
            if d<0 or d>12: continue
            i=int(round(d/0.25)); acc[i]+=img[y,x]; cnt[i]+=1
    ok=cnt>0; P=np.zeros_like(acc)
    for c in range(3): P[:,c]=np.interp(bins,bins[ok],acc[ok,c]/cnt[ok])
    Pl=P.mean(1); isb=(P[:,2]>P[:,0]-5)&(Pl>140)
    d0=bins[np.argmax(Pl>150)]                       # first clearly-light offset: start of band body
    dend=bins[np.nonzero(isb)[0].max()]+1.0          # end of band + AA
    print('band d0 %.2f dend %.2f'%(d0,dend))
    Pf=lambda d: np.array([np.interp(d,bins,P[:,c]) for c in range(3)])
    ink=l<110
    outl=np.zeros((H,W),bool)
    for y in range(y0,y1+1): outl[y,max(0,int(cx(y))-5):int(cx(y))+6]=True
    protect=dil(ink&~outl,1)
    bad=((sat(img)<28)&(l>90)&(l<215))|(l>234)|((img[...,2]>img[...,0]-5)&(l>140))
    skin_ok=~bad&~ink&(l>100)
    f,w=smooth_field(img,skin_ok,2.5)
    n=0
    for y in range(y0,y1+1):
        sc=1.0
        if end_taper: sc=end_taper(y)
        if sc<=0.02: continue
        for k in range(0,16):
            x=int(round(cx(y)))+s*k; d=(x-cx(y))*s
            if d<0 or ink[y,x] or protect[y,x]: continue
            if d<d0: continue
            if d<=dend:
                dd=d0+(d-d0)/sc if sc<1 else d      # narrower band when tapering
                col=Pf(min(dd,12))
                if dd>dend: col=f[y,x] if w[y,x]>0.02 else img[y,x]
                out[y,x]=col; n+=1
            elif d<=dend+7 and bad[y,x] and w[y,x]>0.02:
                out[y,x]=f[y,x]; n+=1
    return out,n
# her left forearm, outer (image-left) outline, skin to the right
C,n1=rim_profile(C,(996,1012),1010,1052,476.0,'right',fitrows=lambda y:y<=1046)
B,n2=rim_profile(B,(996,1012),1010,1056,476.0,'right',end_taper=lambda y: np.clip((1058-y)/6.0,0,1),fitrows=lambda y:y<=1046)
# her right forearm, outer (image-right) outline, skin to the left
C,n3=rim_profile(C,(996,1012),1010,1060,1186.0,'left',fitrows=lambda y:y<=1054)
B,n4=rim_profile(B,(996,1012),1010,1064,1186.0,'left',fitrows=lambda y:y<=1054)
print(n1,n2,n3,n4)
stage_save('s15',C,B)
