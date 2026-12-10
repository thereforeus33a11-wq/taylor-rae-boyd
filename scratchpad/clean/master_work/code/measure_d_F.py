# Pass-bar part (d), measured independently. Thresholds fixed BEFORE running:
#  silhouette IoU >= 0.99 (1x: method 1x vs original crop; 2x: method 2x vs Lanczos 2x of original)
#  edge shift: Canny(30,80) on 1x luminance; for edges matched within 3 px, symmetric mean distance < 1.0 px
#  colour: k-means (k=6, seed 0) regions of the original 1x in Lab; mean dE2000 per region, worst region <= 3.0
#  invented structure (1x): (i) new Canny(30,80) edge chains >= 8 px whose pixels are all > 2 px from any
#     original Canny(10,30) edge; (ii) blobs >= 8 px where |lum(method)-lum(orig)| >= 30 and > 2 px from any
#     original Canny(10,30) edge. Pass = zero of both.
import numpy as np, cv2, json, sys
from scipy import ndimage as ndi
from skimage.color import rgb2lab, deltaE_ciede2000
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
C=S+'/clean'
boxes=json.load(open(C+'/crops/crops.json'))['boxes_x0y0x1y1']
FULL=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1]
def lum(a): return a.astype(np.float32)@np.array([0.299,0.587,0.114],np.float32)
L=lum(FULL); T=90
lab,n=ndi.label(L<T); BGFULL=(lab==lab[0,0])
import os
MDIR=os.environ.get('MDIR',C+'/master_work/trial_F')
METH={'E':(C+'/trial_E',''),'F':(MDIR,''),'F_k10':(MDIR,'_k10'),'original_lanczos2x':None}
crops=['c1_face','c2_ears_choker','c3_hand_cuff','c4_belt_navel_hem','c5_boot_jeanshem']
def rd(p): return cv2.imread(p)[:,:,::-1]
def bgmask(img,seed):
    lab,_=ndi.label(lum(img)<T); ids=np.unique(lab[seed]); ids=ids[ids>0]
    return np.isin(lab,ids)
def iou(a,b): return float((a&b).sum()/max((a|b).sum(),1))
def canny(img,lo,hi): return cv2.Canny(np.clip(lum(img),0,255).astype(np.uint8),lo,hi)>0
res={}
for cr in crops:
    x0,y0,x1,y1=boxes[cr]; O=FULL[y0:y1,x0:x1].copy(); h,w=O.shape[:2]
    O2=cv2.resize(O,(2*w,2*h),interpolation=cv2.INTER_LANCZOS4)
    bgO=BGFULL[y0:y1,x0:x1]; seed=ndi.binary_erosion(bgO,iterations=4)
    bgO2=cv2.resize(bgO.astype(np.uint8),(2*w,2*h),interpolation=cv2.INTER_NEAREST)>0
    seed2=ndi.binary_erosion(bgO2,iterations=8)
    silO=~bgO; silO2=~bgmask(O2,seed2) if seed2.any() else np.ones_like(bgO2)
    eO=canny(O,30,80); eOlo=canny(O,10,30); dOlo=ndi.distance_transform_edt(~eOlo); dO=ndi.distance_transform_edt(~eO)
    labO=rgb2lab(O/255.)
    Z=labO.reshape(-1,3).astype(np.float32); cv2.setRNGSeed(0)
    _,lbl,cent=cv2.kmeans(Z,6,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,50,0.1),5,cv2.KMEANS_PP_CENTERS); lbl=lbl.reshape(h,w)
    res[cr]={}
    for m,p in METH.items():
        if p is None:
            M2=O2; M1=cv2.resize(O2,(w,h),interpolation=cv2.INTER_AREA)
        else:
            M2=rd(f'{p[0]}/{cr}_2x.png'); M1=rd(f'{p[0]}/{cr}{p[1]}_1x.png')
        r={}
        sil1=~bgmask(M1,seed) if seed.any() else np.ones((h,w),bool)
        sil2=~bgmask(M2,seed2) if seed2.any() else np.ones((2*h,2*w),bool)
        r['sil_iou_1x']=round(iou(sil1,silO),4); r['sil_iou_2x']=round(iou(sil2,silO2),4)
        r['bg_share']=round(float(bgO.mean()),3)
        eM=canny(M1,30,80); dM=ndi.distance_transform_edt(~eM)
        a=dM[eO]; b=dO[eM]
        ma=a[a<=3]; mb=b[b<=3]
        r['edge_shift_px']=round(float(np.concatenate([ma,mb]).mean()),3)
        r['edge_shift_p95']=round(float(np.percentile(np.concatenate([ma,mb]),95)),2)
        r['orig_edges_matched']=round(float((a<=3).mean()),3); r['new_edges_matched']=round(float((b<=3).mean()),3)
        g1=lum(O); g2=lum(M1)
        sh,_=cv2.phaseCorrelate(g1.astype(np.float64),g2.astype(np.float64)); r['global_shift']=[round(sh[0],3),round(sh[1],3)]
        dE=deltaE_ciede2000(labO,rgb2lab(M1/255.))
        per=[float(dE[lbl==k].mean()) for k in range(6) if (lbl==k).sum()>20]
        labM=rgb2lab(M1/255.); pm=[float(deltaE_ciede2000(labO[lbl==k].mean(0)[None],labM[lbl==k].mean(0)[None])[0]) for k in range(6) if (lbl==k).sum()>20]
        r['dE_of_region_means_max']=round(max(pm),2)
        r['dE_region_max']=round(max(per),2); r['dE_regions']=[round(v,2) for v in per]; r['dE_p99']=round(float(np.percentile(dE,99)),2)
        # invented structure
        far=dOlo>2
        newE=eM&far; lab_,n_=ndi.label(newE,structure=np.ones((3,3)))
        sz=ndi.sum(newE,lab_,range(1,n_+1)) if n_ else np.array([])
        chains=int((np.array(sz)>=8).sum())
        rr=np.abs(g2-g1)>=30; rr&=far; lab2,n2=ndi.label(rr,structure=np.ones((3,3)))
        sz2=ndi.sum(rr,lab2,range(1,n2+1)) if n2 else np.array([])
        blobs=int((np.array(sz2)>=8).sum())
        r['new_edge_chains']=chains; r['new_blobs']=blobs
        r['new_struct_px']=int(sum(s for s in sz if s>=8)+sum(s for s in sz2 if s>=8))
        r['pass_d']=bool(r['sil_iou_1x']>=0.99 and r['sil_iou_2x']>=0.99 and r['edge_shift_px']<1.0 and r['dE_region_max']<=3.0 and chains==0 and blobs==0)
        res[cr][m]=r
        # diagnostic map at 1x: new edges magenta, new blobs yellow, lost edges cyan, sil diff red
        vis=(M1*0.5).astype(np.uint8).copy()
        big_e=np.isin(lab_,np.where(np.array(sz)>=8)[0]+1) if n_ else np.zeros((h,w),bool)
        big_b=np.isin(lab2,np.where(np.array(sz2)>=8)[0]+1) if n2 else np.zeros((h,w),bool)
        lost=eO&(dM>3)
        vis[lost]=(0,220,220); vis[big_b]=(255,230,0); vis[big_e]=(255,0,255); vis[sil1^silO]=(255,0,0)
        cv2.imwrite(f'{MDIR}/measure/look/diag_{cr}_{m}.png',cv2.resize(vis[:,:,::-1],(2*w,2*h),interpolation=cv2.INTER_NEAREST))
json.dump(res,open(MDIR+'/measure/metrics_d.json','w'),indent=1)
for m in METH:
    print('==',m)
    for cr in crops:
        r=res[cr][m]; print('  ',cr.ljust(18),'IoU',r['sil_iou_1x'],r['sil_iou_2x'],'bg',r['bg_share'],'| shift',r['edge_shift_px'],'p95',r['edge_shift_p95'],'match',r['orig_edges_matched'],r['new_edges_matched'],'g',r['global_shift'],'| dEmax',r['dE_region_max'],'regmean',r['dE_of_region_means_max'],'p99',r['dE_p99'],'| new',r['new_edge_chains'],r['new_blobs'],r['new_struct_px'],'| PASS' if r['pass_d'] else '| fail')
