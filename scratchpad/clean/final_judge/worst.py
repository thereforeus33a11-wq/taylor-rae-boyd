import numpy as np, cv2, json
from scipy import ndimage as ndi
from skimage.color import rgb2lab, deltaE_ciede2000
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'; C=S+'/clean'
boxes=json.load(open(C+'/crops/crops.json'))['boxes_x0y0x1y1']
FULL=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1]
METH={'A_cugan':C+'/trial_A/cugan','B':C+'/trial_B','C':C+'/trial_C','D':C+'/trial_D'}
crops=['c1_face','c2_ears_choker','c3_hand_cuff','c4_belt_navel_hem','c5_boot_jeanshem']
out={}
for cr in crops:
    x0,y0,x1,y1=boxes[cr]; O=FULL[y0:y1,x0:x1]; h,w=O.shape[:2]; labO=rgb2lab(O/255.)
    Z=labO.reshape(-1,3).astype(np.float32); cv2.setRNGSeed(0)
    _,lbl,cent=cv2.kmeans(Z,6,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,50,0.1),5,cv2.KMEANS_PP_CENTERS); lbl=lbl.reshape(h,w)
    for m,p in METH.items():
        M1=cv2.imread(f'{p}/{cr}_1x.png')[:,:,::-1]
        dE=deltaE_ciede2000(labO,rgb2lab(M1/255.))
        # supplementary: tone drift after blurring both (sigma 1.5 px at 1x)
        b=lambda a: cv2.GaussianBlur(a.astype(np.float32),(0,0),1.5)
        dEb=deltaE_ciede2000(rgb2lab(b(O)/255.),rgb2lab(np.clip(b(M1),0,255)/255.))
        rows=[]
        for k in range(6):
            mk=lbl==k
            if mk.sum()<=20: continue
            mL=rgb2lab(M1/255.)[mk].mean(0)
            rows.append((round(float(dE[mk].mean()),2),round(float(dEb[mk].mean()),2),int(mk.sum()),[round(float(v)) for v in cent[k]],[round(float(v)) for v in mL]))
        rows.sort(reverse=True)
        out[f'{cr}|{m}']=rows
        print(cr,m,'worst (dE, dE_blurred, px, origLab, methLab):',rows[0],' blurred-max',max(r[1] for r in rows))
json.dump(out,open('regions_detail.json','w'),indent=0)
