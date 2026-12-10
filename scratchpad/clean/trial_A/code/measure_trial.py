import numpy as np, cv2, json, sys
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab, deltaE_ciede2000
from skimage.feature import blob_log
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
T=S+'/trial_A'; MODELS=['cugan','w2xswin']
BOX=json.load(open(S+'/crops/crops.json'))['boxes_x0y0x1y1']
CROPS=['c1_face','c2_ears_choker','c3_hand_cuff','c4_belt_navel_hem','c5_boot_jeanshem']
# named items, FINAL coords (from AUDIT §1)
ITEMS={
 'c1_face':{'brow_stud':(1028,277,1041,290,'metal'),'nose_hoop':(921,384,942,408,'metal'),'Lear_ball':(1050,388,1062,400,'metal'),
   'Lear_hoop':(1047,392,1070,446,'metal'),'fang_his_right':(914,434,930,456,''),'fang_his_left':(970,428,990,450,''),
   'eye_his_right':(878,325,930,360,''),'eye_his_left':(962,315,1060,356,''),'brow_his_left':(965,288,1042,318,''),
   'mouth':(905,415,998,462,''),'cheek_freckles_R':(875,355,945,395,''),'cheek_freckles_L':(978,352,1045,385,'')},
 'c2_ears_choker':{'Rear_hoop':(840,408,868,462,'metal'),'Lear_hoop':(1047,392,1070,446,'metal'),'choker_strap':(865,490,1045,530,''),
   'spike_outer_L':(866,494,898,522,'metal'),'spike_outer_R':(1018,494,1048,528,'metal'),'spike_inner_L':(902,498,924,516,'metal'),
   'spike_inner_R':(990,498,1014,516,'metal'),'centre_stud':(943,500,962,520,'metal'),'stray_bits_L':(872,515,900,532,''),'stray_bits_R':(1020,518,1048,534,'')},
 'c3_hand_cuff':{'cuff_band':(312,1140,470,1270,''),'cuff_cone1':(335,1165,360,1195,'metal'),'cuff_dome':(365,1195,395,1222,'metal'),
   'cuff_cone2':(400,1225,425,1250,'metal'),'hand':(130,1230,400,1460,''),'nail_tip1':(145,1405,160,1420,''),'nail_tip2':(205,1435,215,1450,''),
   'nail_face':(225,1360,245,1395,'')},
 'c4_belt_navel_hem':{'navel_ball':(936,1068,952,1084,'metal'),'ring_bead':(939,1092,955,1108,'metal'),'navel_ring':(919,1102,973,1143,'metal'),
   'tattoo_L':(765,1138,795,1168,''),'tattoo_R':(1095,1135,1132,1170,''),'belt':(760,1160,1140,1262,''),'buckle':(902,1180,985,1258,''),
   'prong':(905,1214,935,1226,''),'loop1':(812,1168,834,1258,''),'loop2':(1004,1172,1028,1256,''),'loop3':(1052,1168,1078,1258,''),'tee_hem':(760,1030,1140,1062,'')},
 'c5_boot_jeanshem':{'boot':(955,2440,1150,2835,''),'toe_highlight':(1000,2785,1020,2800,''),'jeans_hem':(940,2380,1220,2470,'')}}
def rd(p): return np.asarray(Image.open(p).convert('RGB'))
def lum(a): return a.astype(np.float64)@np.array([0.299,0.587,0.114])
# ---- edge sigma (same method as clean/code/measure.py) ----
def profiles(g,mask=None,gthr=6):
    gy,gx=np.gradient(g); G=np.hypot(gx,gy)
    pk=(G==ndi.maximum_filter(G,3))&(G>gthr)
    if mask is not None: pk&=mask
    ys,xs=np.where(pk)
    if len(ys)==0: return np.zeros((0,49))
    if len(ys)>6000:
        sel=np.random.default_rng(0).choice(len(ys),6000,replace=False); ys,xs=ys[sel],xs[sel]
    nx=gx[ys,xs]/G[ys,xs]; ny=gy[ys,xs]/G[ys,xs]; t=np.arange(-6,6.01,0.25)
    return np.stack([ndi.map_coordinates(g,[ys+ny*d,xs+nx*d],order=1,mode='nearest') for d in t],1)
def step_widths(P,cthr=35):
    t=np.arange(-6,6.01,0.25); lo=P[:,:5].mean(1); hi=P[:,-5:].mean(1); C=hi-lo; rng=P.max(1)-P.min(1)
    ok=(C>cthr)&(C>0.85*rng); W=[]
    for p,l,c in zip(P[ok],lo[ok],C[ok]):
        q=(p-l)/c; i10=np.argmax(q>=0.1); i90=np.argmax(q>=0.9)
        if q[i10]<0.1 or q[i90]<0.9 or i90<=i10 or i10==0: continue
        t10=t[i10-1]+(0.1-q[i10-1])/(q[i10]-q[i10-1]+1e-9)*0.25; t90=t[i90-1]+(0.9-q[i90-1])/(q[i90]-q[i90-1]+1e-9)*0.25
        W.append(t90-t10)
    return np.array(W)
cal=[]
for sg in np.arange(0.15,4.01,0.05):
    vals=[]
    for off in [0,0.25,0.5,0.75]:
        xx=np.arange(64)[None,:]-32-off+0.5; st=np.clip(xx+0.5,0,1)*100*np.ones((64,1))
        vals.append(np.median(step_widths(profiles(ndi.gaussian_filter(st,[0,sg]),gthr=2))))
    cal.append((sg,np.mean(vals)))
cal=np.array(cal)
def sigma(g,scale):
    w=step_widths(profiles(g))
    if len(w)<15: return None,len(w)
    return round(float(np.interp(np.median(w),cal[:,1],cal[:,0],left=0.0))/scale,3),len(w)
# ---- spectrum bands in 1x cycles/px ----
EDGES=[0.005,1/16,1/8,1/4,1/2,1.0]; BN=['<1/16','1/16-1/8','1/8-1/4','1/4-1/2','1/2-1 (beyond 1x)']
def bands(g,scale):
    g=g-g.mean(); h,w=g.shape; F=np.abs(np.fft.fft2(g*np.outer(np.hanning(h),np.hanning(w))))**2/(h*w)
    R=np.sqrt(np.fft.fftfreq(h)[:,None]**2+np.fft.fftfreq(w)[None,:]**2)*scale
    return [float(F[(R>EDGES[i])&(R<=EDGES[i+1])].sum()) for i in range(5)]
def ring_iou(a,b):
    return float((a&b).sum()/max(1,(a|b).sum()))
def outline_mask(rgb):
    L=lum(rgb); sat=rgb.max(2).astype(int)-rgb.min(2)
    return ndi.binary_opening((L>140)&(L<200)&(sat<14),iterations=1)
def classes(lab):
    L,a,b=lab[...,0],lab[...,1],lab[...,2]; C=np.hypot(a,b)
    return {'dark (L*<20)':L<20,'grey outline/metal (C*<8, L* 45-85)':(C<8)&(L>=45)&(L<=85),
            'skin (a*>6,b*>4,L*>55)':(a>6)&(b>4)&(L>55),'red (a*>20,L*<55)':(a>20)&(L<55)}
def freckles(rgb,box):
    x0,y0,x1,y1=box; lab=rgb2lab(rgb[y0:y1,x0:x1]); L=lab[...,0]; a=lab[...,1]
    skin=(a>6)&(L>55); d=ndi.uniform_filter(L,11)-L; d[~ndi.binary_erosion(skin,iterations=2)]=0
    bl=blob_log(np.clip(d,0,None)/20.,min_sigma=0.7,max_sigma=3,threshold=0.08)
    return [(float(y+y0),float(x+x0)) for y,x,s in bl]
out={}
for c in CROPS:
    X0,Y0,X1,Y1=BOX[c]; o=rd(f'{S}/crops/{c}.png'); H,W=o.shape[:2]
    oL=lum(o); olab=rgb2lab(o)
    bic=cv2.resize(o,(2*W,2*H),interpolation=cv2.INTER_CUBIC); lin=cv2.resize(o,(2*W,2*H),interpolation=cv2.INTER_LINEAR)
    bL=lum(bic); linL=lum(lin)
    r={'crop_box_final':BOX[c],'orig_sigma_1x':sigma(oL,1)[0],'bicubic2x_sigma_1x':sigma(bL,2)[0]}
    ob=bands(oL,1); bb=bands(bL,2)
    r['bands_power_orig_1x']=dict(zip(BN[:4],[round(v,2) for v in ob[:4]]))
    r['bands_power_bicubic2x']=dict(zip(BN,[round(v,2) for v in bb]))
    tot=sum(ob[1:4]); r['orig_share']=dict(zip(BN[:4],[round(v/sum(ob[:4]),4) for v in ob[:4]]))
    for m in MODELS:
        y=rd(f'{T}/{m}/{c}_2x.png'); d=rd(f'{T}/{m}/{c}_1x.png'); yL=lum(y); dL=lum(d)
        q={}
        q['seconds']=json.load(open(T+'/timing.json'))[f'{m}/{c}']['seconds']
        q['sigma_2x_in_1x_units']=sigma(yL,2)[0]; q['sigma_1x_down']=sigma(dL,1)[0]
        yb=bands(yL,2); db=bands(dL,1)
        q['band_gain_vs_bicubic2x']=dict(zip(BN,[round(yb[i]/max(bb[i],1e-9),2) for i in range(5)]))
        q['band_gain_1x_down_vs_orig']=dict(zip(BN[:4],[round(db[i]/max(ob[i],1e-9),2) for i in range(4)]))
        q['share_beyond_1x_nyquist']=round(yb[4]/sum(yb),5); q['share_beyond_1x_nyquist_bicubic']=round(bb[4]/sum(bb),5)
        mse=np.mean((d.astype(float)-o)**2); q['roundtrip_psnr_db']=round(10*np.log10(255**2/mse),2)
        # silhouette / outline ring
        q['outline_iou_1x']=round(ring_iou(outline_mask(o),outline_mask(d)),4)
        q['outline_iou_2x_vs_bicubic']=round(ring_iou(outline_mask(bic),outline_mask(y)),4)
        # edge positions at 2x. Strict edges in one image vs sensitive edges in the other, so soft-but-present
        # features in the original are not counted as "new" when the model sharpens them.
        e0s=cv2.Canny(bic,40,100)>0; e0w=cv2.Canny(bic,10,30)>0; e1s=cv2.Canny(y,40,100)>0; e1w=cv2.Canny(y,10,30)>0
        d_new=ndi.distance_transform_edt(~e0w)[e1s]; d_lost=ndi.distance_transform_edt(~e1w)[e0s]
        q['edges_out_strict_to_orig_any_2xpx']=dict(mean=round(float(d_new.mean()),2),p95=round(float(np.percentile(d_new,95)),2),frac_gt2=round(float((d_new>2).mean()),4),n=int(e1s.sum()))
        q['edges_orig_strict_to_out_any_2xpx']=dict(mean=round(float(d_lost.mean()),2),p95=round(float(np.percentile(d_lost,95)),2),frac_gt2=round(float((d_lost>2).mean()),4),n=int(e0s.sum()))
        # same-edge displacement: strict-vs-strict where both exist within 4 px
        d_ss=ndi.distance_transform_edt(~e0s)[e1s]; d_ss=d_ss[d_ss<=4]
        q['edge_shift_matched_2xpx']=dict(mean=round(float(d_ss.mean()),2),p95=round(float(np.percentile(d_ss,95)),2))
        fl=cv2.calcOpticalFlowFarneback(bL.astype(np.uint8),yL.astype(np.uint8),None,0.5,3,21,3,7,1.5,0)
        mg=np.hypot(fl[...,0],fl[...,1]); gm=np.hypot(*np.gradient(ndi.gaussian_filter(bL,1.0)))>15
        q['flow_2xpx_on_strong_edges']=dict(p50=round(float(np.median(mg[gm])),3),p95=round(float(np.percentile(mg[gm],95)),3))
        newe=e1s&(ndi.distance_transform_edt(~e0w)>2); loste=e0s&(ndi.distance_transform_edt(~e1w)>2)
        # 1x changes: luminance residual clusters
        res=np.abs(dL-oL); chg=ndi.binary_opening(res>15,iterations=0) if False else (res>15)
        # colour: per class and per item, dE2000 of region means and per-pixel
        dlab=rgb2lab(d); de=deltaE_ciede2000(olab,dlab)
        q['dE00_pixel_all']=dict(p50=round(float(np.median(de)),2),p95=round(float(np.percentile(de,95)),2),mean=round(float(de.mean()),2))
        cl={}
        for k,msk in classes(olab).items():
            if msk.sum()<50: continue
            cl[k]=dict(n=int(msk.sum()),dE_of_means=round(float(deltaE_ciede2000(olab[msk].mean(0)[None],dlab[msk].mean(0)[None])[0]),2),
                       dE_pixel_p50=round(float(np.median(de[msk])),2),dL_mean=round(float((dlab[...,0]-olab[...,0])[msk].mean()),2))
        q['dE00_by_class']=cl
        # halos/ringing at 2x: overshoot beyond local 7x7 range of linear upscale
        mx=ndi.maximum_filter(linL,7); mn=ndi.minimum_filter(linL,7)
        ov=(yL>mx+10)|(yL<mn-10); bov=(bL>mx+10)|(bL<mn-10)
        lab_,nlab=ndi.label(ov); sizes=ndi.sum(ov,lab_,range(1,nlab+1)) if nlab else np.array([])
        q['overshoot_px_2x']=dict(n=int(ov.sum()),bicubic_n=int(bov.sum()),components_ge8px=int((sizes>=8).sum()))
        def comps(mk,minpx,f=2):
            lb,n=ndi.label(ndi.binary_dilation(mk,iterations=1)); res_=[]
            for i,sl in enumerate(ndi.find_objects(lb)):
                npx=int((mk[sl]&(lb[sl]==i+1)).sum())
                if npx>=minpx: res_.append(dict(px=npx,box_final=[X0+sl[1].start//f,Y0+sl[0].start//f,X0+-(-sl[1].stop//f),Y0+-(-sl[0].stop//f)]))
            return sorted(res_,key=lambda r:-r['px'])
        q['new_edges_2x']=dict(px=int(newe.sum()),blobs=comps(newe,12)[:10]); q['lost_edges_2x']=dict(px=int(loste.sum()),blobs=comps(loste,12)[:10])
        q['changed_1x_lum_gt15']=dict(px=int(chg.sum()),frac=round(float(chg.mean()),4),blobs=comps(chg,6,1)[:10])
        q['changed_1x_lum_gt8_frac']=round(float((res>8).mean()),4)
        new=newe; lost=loste
        # save diagnostic map
        vis=(np.stack([yL]*3,-1)*0.45).astype(np.uint8); vis[ov]=(255,255,0); vis[new]=(255,0,255); vis[lost]=(0,255,255)
        Image.fromarray(vis).save(f'{T}/look/diag_{m}_{c}.png')
        # items
        it={}
        for k,(a0,b0,a1,b1,kind) in ITEMS[c].items():
            x0,y0,x1,y1=max(a0-X0,0),max(b0-Y0,0),min(a1-X0,W),min(b1-Y0,H)
            if x1<=x0 or y1<=y0: continue
            sl=(slice(y0,y1),slice(x0,x1))
            e=dict(dE_of_means=round(float(deltaE_ciede2000(olab[sl].reshape(-1,3).mean(0)[None],dlab[sl].reshape(-1,3).mean(0)[None])[0]),2),
                   dE_pixel_p95=round(float(np.percentile(de[sl],95)),2),
                   psnr=round(float(10*np.log10(255**2/max(1e-6,np.mean((d[sl].astype(float)-o[sl])**2)))),2),
                   sigma_1x_orig=sigma(oL[sl],1)[0],sigma_2x_out_1x_units=sigma(yL[2*y0:2*y1,2*x0:2*x1],2)[0])
            if kind=='metal':
                def mm(lab):
                    C=np.hypot(lab[...,1],lab[...,2]); return (C<14)&(lab[...,0]>30)&(lab[...,0]<95)
                m0=mm(olab[sl]); m1=mm(dlab[sl])
                if m0.sum()>3:
                    c0=np.array(ndi.center_of_mass(m0)); c1=np.array(ndi.center_of_mass(m1)) if m1.sum() else np.array([np.nan,np.nan])
                    e['metal_centroid_shift_1xpx']=round(float(np.hypot(*(c1-c0))),2); e['metal_area_ratio']=round(float(m1.sum()/m0.sum()),3)
                    e['metal_mask_iou']=round(float((m0&m1).sum()/max(1,(m0|m1).sum())),3)
            it[k]=e
        q['items']=it
        r[m]=q
    if c=='c1_face':
        fb=(875-X0,352-Y0,1045-X0,395-Y0)
        f0=freckles(o,fb); r['freckles_orig_n']=len(f0)
        for m in MODELS:
            f1=freckles(rd(f'{T}/{m}/{c}_1x.png'),fb)
            if f0 and f1:
                A=np.array(f0); B=np.array(f1); D=np.hypot(*(A[:,None,:]-B[None,:,:]).transpose(2,0,1))
                matched=int((D.min(1)<=1.5).sum())
            else: matched=0
            r[m]['freckles']=dict(n=len(f1),orig_matched_within_1p5px=matched,orig_n=len(f0))
    out[c]=r; print(c,'done',flush=True)
# variant check on face crops
V=['c1_face','c1_face_E1_MA','c1_face_E1_MB','c1_face_E2_MA']; vc={}
for m in MODELS:
    for v in V[1:]:
        a=rd(f'{S}/crops/{V[0]}.png').astype(int); b=rd(f'{S}/crops/{v}.png').astype(int)
        da=rd(f'{T}/{m}/{V[0]}_1x.png').astype(int); db=rd(f'{T}/{m}/{v}_1x.png').astype(int)
        mo=np.abs(a-b).max(2)>6; mm_=np.abs(da-db).max(2)>6
        far=~ndi.binary_dilation(mo,iterations=12)
        vc[f'{m}:{V[0]} vs {v}']=dict(orig_diff_px=int(mo.sum()),out_diff_px=int(mm_.sum()),iou=round(float((mo&mm_).sum()/max(1,(mo|mm_).sum())),3),
            out_maxdiff_far_from_variant_area=int(np.abs(da-db).max(2)[far].max()))
out['variant_check']=vc
json.dump(out,open(T+'/metrics.json','w'),indent=1)
