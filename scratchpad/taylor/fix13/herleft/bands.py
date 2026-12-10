import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W]
sh0=mask('shorts')>0.5; shirt=mask('shirt')>0.5; glove=mask('glove')>0.5
n,lab,st,cen=cv2.connectedComponentsWithStats(sh0.astype(np.uint8),8)
sh=np.isin(lab,[i for i in range(1,n) if st[i,4]>2000])
# full shorts incl. part hidden behind glove
full=sh.copy()
def colext(m,x):
    ys=np.nonzero(m[:,x])[0]; return (ys.min(),ys.max()) if len(ys) else None
t0=colext(sh,868)[0]; t1=colext(sh,926)[0]
for x in range(845,943):
    top=colext(sh,x)[0] if (x<=868 and colext(sh,x)) else int(round(np.interp(x,[868,926],[t0,t1])))
    if x>=926 and colext(sh,x): top=colext(sh,x)[0]
    bot=int(round(np.interp(x,[845,942],[1093,1120])))
    full[top:bot+1,x]=True
full=cv2.morphologyEx(full.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(bool)
Image.fromarray((full*255).astype(np.uint8)).save('m/shorts_full.png')
ytop=np.full(W,10**6); ybot=np.full(W,-10**6)
for x in np.nonzero(full.any(0))[0]:
    ys=np.nonzero(full[:,x])[0]; ytop[x]=ys.min(); ybot[x]=ys.max()
up=np.zeros_like(full); up[1:]=full[:-1]      # pixel above is shorts
dn=np.zeros_like(full); dn[:-1]=full[1:]      # pixel below is shorts
topE=full&~up; botE=full&~dn
def dist_to(m): return cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)
dT=cv2.GaussianBlur(dist_to(topE),(0,0),1.5); dB=cv2.GaussianBlur(dist_to(botE),(0,0),1.5)
def smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
haveshorts=(ytop<10**6)[None,:]
waist=haveshorts&(yy<ytop[None,:])&(dT<=19.0)&~full&(yy>930)
wl=18+26*smoothstep(930,1008,xx.astype(np.float32))
leg=haveshorts&(yy>ybot[None,:])&(dB<=wl)&~full&(yy<1330)
dSh=dist_to(shirt); dShs=cv2.GaussianBlur(dSh,(0,0),1.2)
armpoly=poly([(836,555),(975,555),(975,705),(845,705)])>0.5
sleeve=armpoly&(dShs<=12.5)&~shirt&(yy>560)
ub=(poly([(640,595),(846,595),(848,700),(640,700)])>0.5)&~armpoly
under=ub&(dShs<=9.0)&~shirt&(yy>600)
# keep the underbust strip on the torso only: cut it at the arm's front outline
C1a=load('w/C1a.png'); pts=line_center(C1a,560,712,828,858,thr=90)
co=np.polyfit(pts[:,1],pts[:,0],2); xa=np.polyval(co,np.arange(H))
armfront=(yy>=560)&(yy<712)&(xx>=xa[:,None]-1.0)
under&=~armfront
B={'waist':waist,'leg':leg,'sleeve':sleeve,'under':under}
# sleeve band: distance to the SLEEVE only (not to the shirt torso left of the arm line)
sleeveshirt=shirt&(xx>=xa[:,None]+3.0)&(yy<592)
cols=[];sbs=[]
for x in range(846,941):
    ys=np.nonzero(sleeveshirt[540:620,x])[0]
    if len(ys): cols.append(x); sbs.append(540+ys.max())
cs=np.polyfit(cols,sbs,2); xr=np.arange(W); sbf=np.polyval(cs,xr)
print('sleeve bottom fit', [(x,round(float(np.polyval(cs,x)),1)) for x in (846,870,900,930,945)])
# vertical band of constant 12.5 px under the fitted sleeve edge (projected band on a vertical arm)
sleeve=armpoly&(yy>sbf[None,:]+0.0)&(yy<=sbf[None,:]+12.5)&~shirt&(yy>560)&(xx>=xa[:,None]+0.5)
B['sleeve']=sleeve; B['under']=under
print('arm line', [(int(y),round(float(np.polyval(co,y)),1)) for y in (580,620,660,700)])
for k,v in B.items(): Image.fromarray((v*255).astype(np.uint8)).save('m/band_'+k+'.png')
C=load('w/C1a.png'); vis=C*0.6
cols={'waist':(255,255,0),'leg':(0,255,255),'sleeve':(255,0,255),'under':(0,255,0)}
for k,v in B.items(): vis[v]=vis[v]*0.4+np.array(cols[k])*0.6
vis[full&~sh]=vis[full&~sh]*0.5+np.array([255,128,0])*0.5
save(vis,'w/bands_vis.png')
