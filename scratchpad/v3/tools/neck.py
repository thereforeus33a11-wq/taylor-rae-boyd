# Choker band, neck sides, shoulder line, silhouette.
import sys, json, math, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src=sys.argv[1]
a=np.array(Image.open(src).convert('RGB')).astype(int); L=a.mean(2); R,G,B=a[...,0],a[...,1],a[...,2]
res={}
blk=L<35
sub=blk[495:545,770:930]; lab,n=ndi.label(sub)
big=np.argmax(np.bincount(lab.ravel())[1:])+1; ch=lab==big
ys,xs=np.nonzero(ch); xs=xs+770; ys=ys+495
cols={}
for x in range(xs.min(),xs.max()+1):
    yy=ys[xs==x]
    if len(yy): cols[x]=(int(yy.min()),int(yy.max()))
xa=np.array(sorted(cols)); top=np.array([cols[x][0] for x in xa]); bot=np.array([cols[x][1] for x in xa])
inner=(xa>xa.min()+8)&(xa<xa.max()-8)
ct=np.polyfit(xa[inner],top[inner],1); cb=np.polyfit(xa[inner],bot[inner],1)
res['choker']=dict(x0=int(xa.min()),x1=int(xa.max()),centre_x=float((xa.min()+xa.max())/2),
   top_slope_deg=math.degrees(math.atan(ct[0])),bottom_slope_deg=math.degrees(math.atan(cb[0])),
   top_at_x0=float(np.polyval(ct,xa.min())),top_at_x1=float(np.polyval(ct,xa.max())),
   bot_at_x0=float(np.polyval(cb,xa.min())),bot_at_x1=float(np.polyval(cb,xa.max())),
   height_mean=float(np.mean(bot[inner]-top[inner])),top_min_y=int(top.min()),bot_max_y=int(bot.max()),
   left_end_y=(int(cols[xa.min()][0]),int(cols[xa.min()][1])),right_end_y=(int(cols[xa.max()][0]),int(cols[xa.max()][1])))
# per-column sample
res['choker']['samples']={int(x):cols[int(x)] for x in xa[::10]}
# neck: skin span between chin and choker, and below choker
skin=(R>120)&(R-G>12)&(R-B>10)
neck={}
for y in list(range(500,512))+list(range(534,560,2)):
    row=skin[y,760:930]; xs_=np.nonzero(row)[0]
    if len(xs_):
        # largest run containing centre region
        lab,n=ndi.label(row); 
        best=None
        for i in range(1,n+1):
            ii=np.nonzero(lab==i)[0]
            if ii.min()<=85<=ii.max() or best is None or len(ii)>len(best): 
                if ii.min()<=85<=ii.max(): best=ii; break
                best=ii if best is None or len(ii)>len(best) else best
        neck[y]=(int(best.min()+760),int(best.max()+760))
res['neck_rows']=neck
# silhouette vs background (grey ~#B2AFAF): background = low saturation, L in 150-195
sat=a.max(2)-a.min(2)
bg=(sat<14)&(L>150)&(L<200)
fig=~bg
fig=ndi.binary_opening(fig,iterations=2)
# shoulder tops: topmost figure pixel per column for x in 560..1120 below y 520
prof={}
for x in range(560,1121,10):
    col=fig[520:760,x]; yy=np.nonzero(col)[0]
    prof[x]=int(yy[0]+520) if len(yy) else None
res['shoulder_top_profile']=prof
json.dump(res,open(sys.argv[2],'w'),indent=1)
print(json.dumps({k:v for k,v in res.items()},indent=0)[:3000])
