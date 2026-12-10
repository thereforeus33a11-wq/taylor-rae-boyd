import numpy as np, cv2, json
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
k=1.2148899; DX=120; CX=830.5; YB=536.0
def load(p): return cv2.imread(S+'/'+p)[:,:,::-1].astype(np.float32)
def lum(im): return im@np.array([0.299,0.587,0.114],np.float32)
IM={'source':load('new_body/user_front_clothed_51489.png'),'T0':load('new_body/test/T0.png'),
    'T5':load('new_body/tall5/T5.png'),'T8_E2':load('new_body/detail/v4/T8_E2.png'),
    'final_E2_MB':load('new_body/detail/mouth/final_E2_MB.png'),'final_E1_MA':load('new_body/detail/mouth/final_E1_MA.png')}
# regions in FINAL coords; kind head (y<490) or body
R={'face':(890,260,1060,470,'head'),'hair':(760,110,960,300,'head'),
 'metal_head':[(1022,272,1046,296),(838,400,872,462),(1044,382,1082,452)],
 'choker':(865,488,1048,532,'body'),
 'metal_body':[(915,1060,980,1150),(898,1176,990,1260),(305,1135,475,1275),(1445,1145,1585,1275)],
 'hands':[(130,1270,400,1460),(1500,1270,1800,1440)],
 'tee':(650,560,1250,1000,'body'),'jeans':(640,1280,1260,2380,'body'),'boots':(730,2450,1230,2830,'body'),
 'belt':(670,1160,1230,1260,'body')}
def to_t0(x,y,kind):
    if kind=='head': return x-DX,y
    return CX+(x-DX-CX)/k, YB+(y-YB)/k
def boxes(name):
    v=R[name]
    if isinstance(v,tuple): return [v[:4]],v[4] if len(v)>4 else 'body'
    return v,('head' if name=='metal_head' else 'body')
# calibration: proxy -> gaussian sigma
def profiles(g,mask=None,gthr=6):
    gy,gx=np.gradient(g); G=np.hypot(gx,gy)
    pk=(G==ndi.maximum_filter(G,3))&(G>gthr)
    if mask is not None: pk&=mask
    ys,xs=np.where(pk)
    if len(ys)==0: return np.zeros((0,49))
    if len(ys)>6000:
        sel=np.random.default_rng(0).choice(len(ys),6000,replace=False); ys,xs=ys[sel],xs[sel]
    nx=gx[ys,xs]/G[ys,xs]; ny=gy[ys,xs]/G[ys,xs]
    t=np.arange(-6,6.01,0.25)
    P=np.stack([ndi.map_coordinates(g,[ys+ny*d,xs+nx*d],order=1,mode='nearest') for d in t],1)
    return P
def step_widths(P,cthr=35):
    t=np.arange(-6,6.01,0.25)
    lo=P[:,:5].mean(1); hi=P[:,-5:].mean(1); C=hi-lo
    rng=P.max(1)-P.min(1)
    ok=(C>cthr)&(C>0.85*rng)
    W=[]
    for p,l,c in zip(P[ok],lo[ok],C[ok]):
        q=(p-l)/c
        i10=np.argmax(q>=0.1); i90=np.argmax(q>=0.9)
        if q[i10]<0.1 or q[i90]<0.9 or i90<=i10: continue
        # linear interp
        t10=t[i10-1]+(0.1-q[i10-1])/(q[i10]-q[i10-1]+1e-9)*0.25
        t90=t[i90-1]+(0.9-q[i90-1])/(q[i90]-q[i90-1]+1e-9)*0.25
        W.append(t90-t10)
    return np.array(W)
def line_fwhm(P,cthr=35):
    t=np.arange(-6,6.01,0.25)
    # gradient peak is on a line flank; recentre: look for dark dip within profile with both ends brighter
    ends=np.minimum(P[:,:3].mean(1),P[:,-3:].mean(1)); mn=P.min(1); D=ends-mn
    ok=(D>cthr)&(np.abs(P[:,:3].mean(1)-P[:,-3:].mean(1))<0.35*D)
    W=[]
    for p,e,m,d in zip(P[ok],ends[ok],mn[ok],D[ok]):
        h=m+d/2; below=np.where(p<=h)[0]
        if len(below)==0: continue
        i0,i1=below[0],below[-1]
        if i0==0 or i1==len(p)-1: continue
        W.append((i1-i0+1)*0.25)
    return np.array(W)

cal=[]
for sg in np.arange(0.2,4.01,0.05):
    vals=[]
    for off in [0,0.25,0.5,0.75]:
        xx=np.arange(64)[None,:]-32-off+0.5; st=np.clip(xx+0.5,0,1)*100*np.ones((64,1))
        b=ndi.gaussian_filter(st.astype(np.float64),[0,sg])
        w=step_widths(profiles(b,gthr=2)); vals.append(np.median(w))
    cal.append((sg,np.mean(vals)))
cal=np.array(cal)
def to_sigma(w): return float(np.interp(w,cal[:,1],cal[:,0],left=0.0))
def spectrum_share(g):
    g=g-g.mean(); h,w=g.shape
    win=np.outer(np.hanning(h),np.hanning(w)); F=np.abs(np.fft.fft2(g*win))**2
    fy=np.fft.fftfreq(h); fx=np.fft.fftfreq(w); Rr=np.sqrt(fy[:,None]**2+fx[None,:]**2)
    tot=F[Rr>0.005].sum()
    return dict(low8=float(F[(Rr>0.005)&(Rr<=0.0625)].sum()/tot), above_quarter=float(F[Rr>0.125].sum()/tot), above_half=float(F[Rr>0.25].sum()/tot))
out={}
print('cal step 10-90 width at sigma 0.3,0.5,1,1.5,2:',[round(float(np.interp(v,cal[:,0],cal[:,1])),2) for v in (0.3,0.5,1,1.5,2)])
def stats(P,scale):
    w=step_widths(P); lw=line_fwhm(P)
    sw=float(np.median(w)) if len(w)>=15 else None
    return dict(n_steps=int(len(w)),step_w10_90_px=round(sw,2) if sw else None,
        step_sigma_px=round(to_sigma(sw),2) if sw else None,
        step_sigma_T0px=round(to_sigma(sw)/scale,2) if sw else None,
        n_lines=int(len(lw)),line_fwhm_px=round(float(np.median(lw)),2) if len(lw)>=15 else None)
out={}
for name in R:
    bl,kind=boxes(name)
    out[name]={}
    for key,im in IM.items():
        isT0=key in('source','T0')
        if key=='source' and name in('tee','jeans','boots','belt'): continue
        g=lum(im).astype(np.float64); Ps=[]; specs=[]
        for (x0,y0,x1,y1) in bl:
            if isT0:
                kk='head' if (kind=='head' or y1<=490) else 'body'
                a=to_t0(x0,y0,kk); b=to_t0(x1,y1,kk)
                x0_,y0_,x1_,y1_=int(a[0]),int(a[1]),int(np.ceil(b[0])),int(np.ceil(b[1]))
            else: x0_,y0_,x1_,y1_=x0,y0,x1,y1
            m=np.zeros(g.shape,bool); m[y0_:y1_,x0_:x1_]=True
            Ps.append(profiles(g,mask=m)); specs.append(spectrum_share(g[y0_:y1_,x0_:x1_]))
        P=np.concatenate(Ps)
        scale=1.0 if (isT0 or kind=='head') else k
        d=stats(P,scale)
        d.update({k2:round(float(np.mean([q[k2] for q in specs])),4) for k2 in specs[0]})
        out[name][key]=d
for key,im in IM.items():
    g=lum(im).astype(np.float64); sat=im.max(2)-im.min(2)
    ring=(g>145)&(g<195)&(sat<12); ring=ndi.binary_opening(ring,iterations=1)
    m=ndi.binary_dilation(ring,iterations=3)
    # exclude head region for body-bearing images is not needed: report whole
    out.setdefault('outline',{})[key]=stats(profiles(g,mask=m),1.0)
json.dump(dict(method='Edges: gradient-peak pixels, profile sampled along the gradient +-6 px. step_w10_90 = 10-90% rise width of step-like edges; step_sigma = Gaussian blur sigma that gives that width on an ideal pixel step; step_sigma_T0px = same divided by 1.215 for body regions of T5/T8/finals (object scale of T0). line_fwhm = width at half depth of dark lines. Spectrum shares are of luminance power, Hann-windowed, freq in cycles/px (Nyquist 0.5).',
  calibration=[[round(a,2),round(b,3)] for a,b in cal[::4]],regions_final_coords=R,results=out),open(S+'/clean/work/softness.json','w'),indent=1)
hdr=['source','T0','T5','T8_E2','final_E2_MB','final_E1_MA']
print('cells: step sigma px (T0-scale) | line fwhm | spectrum share above 0.125 c/px')
for name,v in out.items():
    print(name)
    for h in hdr:
        if h in v:
            d=v[h]; print('   ',h.ljust(12),'sig',d['step_sigma_px'],'(',d['step_sigma_T0px'],') n',d['n_steps'],' line',d['line_fwhm_px'],'n',d['n_lines'],' hf>.125',d.get('above_quarter'),' hf>.25',d.get('above_half'),' low1/8',d.get('low8'))
