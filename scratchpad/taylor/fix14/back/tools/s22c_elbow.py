# s22c: her-left inner arm outline (x~634, y 740-790). s4 relined it from y 756 down as a straight vertical
# stroke, which left a kink/stair-step where it meets the slanted line above (and v13 dark pixels at x 634
# went lighter). Re-render the edge strip crisply along one smooth centre line:
# skin -> rim band (3 px: 2 px band + 1 px bright edge) -> outline (measured width) -> background,
# each with exact box-filter coverage, so nothing gets softer, thinner or lighter.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s22b')
Y0,Y1=738,792
BAND=np.array([179,191,205.]); EDGE=np.array([201,220,233.])
def measure(img,y,xa,xb):
    px=img[y,xa:xb]; l=px.mean(1); st=px.max(1)-px.min(1); d=np.clip((175-l)/(175-17),0,1)*(st<45); xs=np.arange(xa,xb)+0.5
    return (d*xs).sum()/d.sum(), d.sum()
def fix(img):
    ys=np.arange(Y0-10,Y1+10)
    m=[measure(img,y,622,646) for y in ys]; cs=np.array([a for a,_ in m]); ws=np.array([b for _,b in m])
    k=17; pad=np.pad(cs,(k//2,k//2),mode='edge'); sm=np.convolve(pad,np.ones(k)/k,'valid')
    n=len(ys); r=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/8.0,0,1); cfit=cs*(1-r)+sm*r
    pw=np.pad(ws,(k//2,k//2),mode='edge'); wfit=np.convolve(pw,np.ones(k)/k,'valid')
    out=img.copy(); SS=8; sub=(np.arange(SS)+0.5)/SS
    for j,y in enumerate(ys):
        if y<Y0 or y>=Y1: continue
        c=cfit[j]; wl=max(wfit[j],2.6)
        skin=img[y,int(c)-9]
        a=c-wl/2; b=c+wl/2
        for x in range(int(np.floor(a-3))-2,int(np.ceil(b))+2):
            u=x+sub
            ink=((u>=a)&(u<b)).mean(); edge=((u>=a-1)&(u<a)).mean(); band=((u>=a-3)&(u<a-1)).mean()
            bg=(u>=b).mean(); sk=(u<a-3).mean()
            out[y,x]=ink*INK+edge*EDGE+band*BAND+bg*BG+sk*skin
    print('centre range',cfit.min().round(2),cfit.max().round(2),'width',wfit.min().round(2),wfit.max().round(2))
    return out
C2=fix(C); B2=fix(B)
# keep C/B identical on skin both images show: s22b (bare-only flank smoothing) also changed a few pixels
# below the shorts hem where the clothed image shows the same skin -> copy those into the clothed image.
Ca,Ba=stage_load('s22')
m=(np.abs(B-Ba).max(2)>0)&(np.abs(Ca-Ba).max(2)<=3)
C2[m]=B2[m]; print('flank pixels synced into clothed',int(m.sum()))
# clothed: the cream fringe between rim band and outline just under the right shorts hem (the same fringe
# s22b removed in the bare image) -> bright band edge; warm AA pixels there -> band edge/ink mix of equal luminance.
EDGE2=np.array([201,218,229.])
R=box(1044,1072,1072,1106)
I=C2; l=lum(I)
cream=R&(I[...,0]>=245)&(I[...,0]-I[...,2]<60)&(I[...,1]>212)
warm=R&~cream&(I[...,0]-I[...,2]>45)&(l>120)&(l<215)&dil(cream,1)&dil(l<80,1)
I[cream]=EDGE2
a=((l[warm]-17)/(lum(EDGE2[None,None])[0,0]-17)).clip(0,1)[:,None]
I[warm]=EDGE2*a+INK*(1-a)
print('cream fringe px',int(cream.sum()),'warm AA px',int(warm.sum()))
# faint isolated background specks (3-12 levels off BG, >=7 of 8 neighbours plain BG): e.g. the dotted column
# beside the right side of the neck at x 980-990, y 345-394 -> BG.
def despeck(J):
    dev=np.abs(J-BG).max(2); k=np.ones((3,3),np.uint8); k[1,1]=0
    nb=cv2.filter2D((dev<3).astype(np.uint8),-1,k,borderType=cv2.BORDER_CONSTANT)
    iso=(dev>=3)&(dev<=14)&(nb>=7); J[iso]=BG; return int(iso.sum())
def despeck_all(J):
    t=0
    for _ in range(6):
        k=despeck(J); t+=k
        if k==0: break
    return t
print('specks cleared C',despeck_all(C2),'B',despeck_all(B2))
stage_save('s22c',C2,B2)
