"""Fix round 3: navel bead + ring band shading, right outer choker spike. Works on the shared (non-variant) 2x art."""
import sys, json; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix3/code')
from z import *
from scipy import ndimage as nd
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix3/'
M=m2(d=P+'prev_masters').astype(float); F=up2(fin()).astype(float)
L=lambda a:a@[0.299,0.587,0.114]
out=M.copy(); info={}
def ss(fn, x0,y0,x1,y1,k=8):
    """supersampled coverage of boolean fn(x,y) over pixel grid (pixel centres at integer coords)"""
    ys,xs=np.mgrid[y0:y1:1.0/k, x0:x1:1.0/k]; ys=ys-0.5+0.5/k; xs=xs-0.5+0.5/k
    c=fn(xs,ys).astype(float)
    return c.reshape(y1-y0,k,x1-x0,k).mean((1,3))
def smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def usm_clamped(a,sig,amt,r=2):
    b=np.stack([nd.gaussian_filter(a[...,c],sig) for c in range(3)],-1)
    s=a+amt*(a-b)
    lo=np.stack([nd.minimum_filter(a[...,c],2*r+1) for c in range(3)],-1)
    hi=np.stack([nd.maximum_filter(a[...,c],2*r+1) for c in range(3)],-1)
    return np.clip(s,lo,hi)

# ---------------- navel ring + bead ----------------
bx0,by0,bx1,by1=1820,2150,1966,2310
m=M[by0:by1,bx0:bx1]; f=F[by0:by1,bx0:bx1]
H,W=m.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(float); X=xx+bx0; Y=yy+by0
ring=(m[...,1]<185)&((m[...,0]-m[...,1])<38)
lab,n=nd.label(ring); sz=nd.sum(ring,lab,range(1,n+1)); ring=lab==(1+np.argmax(sz))
ocx,ocy,oR,icx,icy,iR=np.load(P+'work/ringfit.npy')
# bead geometry, measured on the final (bicubic 2x): outer dark rim radius 17.5, metal radius 15
BCX,BCY=1891.0,2195.5; RM,RO=15.0,17.0
info['bead']=dict(cx=BCX,cy=BCY,metal_r=RM,outer_r=RO)
rb=np.hypot(X-BCX,Y-BCY)
# skin estimate (normalized convolution from non-metal pixels)
metal_any=nd.binary_dilation(ring|(rb<RO+1),iterations=3)
w=(~metal_any).astype(float); sk=np.stack([nd.gaussian_filter(m[...,c]*w,4) for c in range(3)],-1)/np.maximum(nd.gaussian_filter(w,4),1e-3)[...,None]
# 1) remove fillets: in the top sector, ring pixels outside the fitted outer circle and outside the bead
ang=np.degrees(np.arctan2(Y-ocy,X-ocx))
top=np.abs(ang+90)<60
cov_ring=ss(lambda x,y: np.hypot(x+bx0-ocx,y+by0-ocy)<oR, 0,0,W,H)
amask=nd.binary_dilation(ring,iterations=4)&top&(rb>=RO)
base=m.copy()
base[amask]=(cov_ring[...,None]*m+(1-cov_ring[...,None])*sk)[amask]
# 2) ring tube shading: dark edge lines + one narrow highlight along the band (ring pixels only, bead excluded later)
filled=nd.binary_fill_holes(ring|(rb<RO))
hole=np.hypot(X-icx,Y-icy)<iR
band=(np.hypot(X-ocx,Y-ocy)<oR+1)&~hole&ring
d_out=np.hypot(X-ocx,Y-ocy); d_out=oR-d_out          # px inside the outer edge
d_in=np.hypot(X-icx,Y-icy)-iR                          # px outside the inner edge
t=np.clip(d_in/np.maximum(d_in+d_out,1),0,1)
edge_d=np.minimum(d_out,d_in)
dark=0.70+0.30*smoothstep(0.6,2.6,edge_d)
# highlight position per angle: where the master's own (angle-smoothed) shading peaks; strength from the art's peak/mean
Lm=L(m); Lf=L(f)
th=np.degrees(np.arctan2(Y-ocy,X-ocx))
nb=72; tb=10
prof_m=np.zeros((nb,tb)); prof_f=np.zeros((nb,tb))
bi=((th+180)/360*nb).astype(int)%nb; ti=np.clip((t*tb).astype(int),0,tb-1)
inner_ok=band&(edge_d>1.5)
for a in range(nb):
    for b in range(tb):
        s=inner_ok&(bi==a)&(ti==b)
        prof_m[a,b]=Lm[s].mean() if s.any() else np.nan
        s2=band&(bi==a)&(ti==b)&(edge_d>3)
        prof_f[a,b]=Lf[s2].mean() if s2.any() else np.nan
def circ_smooth(p,s):
    q=np.nan_to_num(p,nan=np.nanmean(p)); return nd.gaussian_filter1d(q,s,axis=0,mode='wrap')
pm=circ_smooth(prof_m,1.5); pf=circ_smooth(prof_f,2.0)
tc=(np.arange(tb)+0.5)/tb
valid=(tc>0.15)&(tc<0.85)
tpk=np.array([tc[valid][np.argmax(pm[a,valid])] for a in range(nb)])
strength=np.clip((np.nanmax(pf[:,valid],1)-np.nanmean(pf[:,valid],1))/30.0,0.25,1.0)
tpk=np.clip(nd.gaussian_filter1d(tpk,4.0,mode='wrap'),0.32,0.68); strength=nd.gaussian_filter1d(strength,2.0,mode='wrap')
# interpolate per pixel
fa=(th+180)/360*nb-0.5; a0=np.floor(fa).astype(int)%nb; a1=(a0+1)%nb; wa=fa-np.floor(fa)
tp=tpk[a0]*(1-wa)+tpk[a1]*wa; st=strength[a0]*(1-wa)+strength[a1]*wa
widthpx=np.maximum(d_in+d_out,1)
hl=st*np.exp(-(((t-tp)*widthpx)/1.6)**2)
HLC=np.array([232,226,220.])
info['ring']=dict(outer=[ocx,ocy,oR],inner=[icx,icy,iR],dark_edge='0.70 at edge to 1.0 at 2.6px',hl_sigma_px=1.6,hl_colour=HLC.tolist(),hl_amp=0.5)
shaded=base*dark[...,None]
shaded=shaded*(1-0.5*hl[...,None])+HLC*0.5*hl[...,None]
# coverage-weighted: apply only to band pixels; band edge AA from the master's own AA (multiply works on AA pixels too)
bandsoft=nd.binary_dilation(band,iterations=1)&~top | (band)
wt=bandsoft.astype(float)
# fade the change over the master's AA edge: weight by metal-ness of the master pixel
metal_w=np.clip((185-m[...,1])/40,0,1)*np.clip((38-(m[...,0]-m[...,1]))/10,0,1)
wt=wt*metal_w
new=base*(1-wt[...,None])+shaded*wt[...,None]
# 3) bead: sphere drawn over the ring top
# interior: art shading (bicubic final) radially mapped so its 0..13.5 px maps to 0..15 px, then clamped sharpening
r_src=15.0
sx=BCX+(X-BCX)*r_src/RM; sy=BCY+(Y-BCY)*r_src/RM
interior=np.stack([nd.map_coordinates(F[...,c],[sy,sx],order=3) for c in range(3)],-1)
interior=usm_clamped(interior,1.6,1.2,2)
# rim colour: dark outline from the art
ann=(np.hypot(X-BCX,Y-BCY)>15)&(np.hypot(X-BCX,Y-BCY)<19)&(Y<BCY)
lum=Lf[ann]; rimc=np.median(f[ann][lum<np.percentile(lum,20)],0)
rimc=0.5*rimc+0.5*np.array([40.,36.,36.])  # the art's outline, less navel-red (its blur mixes in the skin shading)
info['bead']['rim_rgb']=rimc.round(1).tolist()
cov_m=ss(lambda x,y: np.hypot(x+bx0-BCX,y+by0-BCY)<RM,0,0,W,H)
cov_o=ss(lambda x,y: np.hypot(x+bx0-BCX,y+by0-BCY)<RO,0,0,W,H)
bead=cov_m[...,None]*interior+(cov_o-cov_m)[...,None]*rimc
new=new*(1-cov_o[...,None])+bead
# ensure one small bright highlight on the bead: keep the art's brightest spot, crisp
info['bead']['max_lum_inside']=float(L(new)[cov_m>0.99].max())
out[by0:by1,bx0:bx1]=new

# ---------------- right outer choker spike ----------------
sx0,sy0,sx1,sy1=2036,975,2096,1042
m=M[sy0:sy1,sx0:sx1]; H,W=m.shape[:2]
yy,xx=np.mgrid[0:H,0:W].astype(float); X=xx+sx0; Y=yy+sy0
TIP=np.array([2082.0,1008.7])
U0=np.array([2050.0,998.0]); L0=np.array([2050.0,1026.0])   # centre-lines of the art's edge strokes (measured on the final)
SW=2.6  # stroke width at 2x
def sdist(px,py,A,B):
    ax,ay=A; bx,by=B; vx,vy=bx-ax,by-ay; ln=np.hypot(vx,vy)
    tt=np.clip(((px-ax)*vx+(py-ay)*vy)/ln**2,-10,1); cx=ax+tt*vx; cy=ay+tt*vy
    return np.hypot(px-cx,py-cy), tt
def side(px,py,A,B):
    return (B[0]-A[0])*(py-A[1])-(B[1]-A[1])*(px-A[0])
UA=U0+(U0-TIP)*0.25; LA=L0+(L0-TIP)*0.25   # extend lines a bit to the left
def f_stroke(x,y):
    x=x+sx0; y=y+sy0
    du,_=sdist(x,y,UA,TIP); dl,_=sdist(x,y,LA,TIP)
    return (du<SW/2)|(dl<SW/2)
def f_tri(x,y):
    x=x+sx0; y=y+sy0
    return (side(x,y,UA,TIP)>=0)&(side(x,y,LA,TIP)<=0)&(x>UA[0])
cov_s=ss(f_stroke,0,0,W,H); cov_t=ss(f_tri,0,0,W,H)
cov_in=np.clip(cov_t-cov_s,0,1); cov_ext=np.clip(1-cov_t-cov_s*(1-cov_t),0,1)
cov_s=np.clip(1-cov_in-cov_ext,0,1)
Lm=L(m)
strk=np.median(m[(Lm<60)&(X>2046)&(X<2072)&(Y>1012)&(Y<1032)],0)
grey=np.median(m[(Lm>160)&(Lm<185)&(X>2075)&(Y>1016)&(Y<1030)],0)
info['spike']=dict(tip=TIP.tolist(),upper_line=[UA.tolist(),TIP.tolist()],lower_line=[LA.tolist(),TIP.tolist()],stroke_w=SW,stroke_rgb=strk.round(1).tolist(),outline_grey=grey.round(1).tolist())
# interior colour: master, but near the tip (x>=2071) take the colour at the same fraction between the lines at x=2071
def frac_at(x,y):
    yu=UA[1]+(TIP[1]-UA[1])*(x-UA[0])/(TIP[0]-UA[0]); yl=LA[1]+(TIP[1]-LA[1])*(x-LA[0])/(TIP[0]-LA[0])
    return (y-yu)/np.maximum(yl-yu,0.3)
fr=np.clip(frac_at(X,Y),0,1); xr=2071.0
yu=UA[1]+(TIP[1]-UA[1])*(xr-UA[0])/(TIP[0]-UA[0]); yl=LA[1]+(TIP[1]-LA[1])*(xr-LA[0])/(TIP[0]-LA[0])
ref=np.stack([nd.map_coordinates(m[...,c],[yu+fr*(yl-yu)-sy0,np.full_like(fr,xr-sx0)],order=1) for c in range(3)],-1)
wtip=smoothstep(2067,2071,X)[...,None]
inter=m*(1-wtip)+ref*wtip
# exterior: flat outline grey in the smear zone (below the lower stroke for x>=2058, and round the tip), master elsewhere
dl,tl=sdist(X,Y,LA,TIP); dt=np.hypot(X-TIP[0],Y-TIP[1])
below=side(X,Y,LA,TIP)>0
zone=((below&(dl<SW/2+4.5)&(X>=2058)&(tl<1.0))|(dt<6))&(cov_t<1)
# keep any genuinely dark/other art below (the chain bits) out of the zone: only replace light-grey-ish smear pixels
zone&=(Lm>95)
zw=nd.gaussian_filter(zone.astype(float),0.7)
ext=m*(1-zw[...,None])+grey*zw[...,None]
spike=cov_s[...,None]*strk+cov_in[...,None]*inter+cov_ext[...,None]*ext
# fade the whole edit in from x=2046..2050 so the stroke start joins the base cleanly
wl=smoothstep(2045,2050,X)[...,None]
out[sy0:sy1,sx0:sx1]=m*(1-wl)+spike*wl

out=np.clip(np.round(out),0,255).astype(np.uint8)
Image.fromarray(out).save(P+'work/E2_MB_fix3_2x.png')
json.dump(info,open(P+'fix3_params.json','w'),indent=1,default=float)
print(json.dumps(info,default=float))
