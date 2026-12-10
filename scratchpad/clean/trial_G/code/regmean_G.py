import numpy as np, cv2, json
from skimage.color import rgb2lab, deltaE_ciede2000
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'; C=S+'/clean'
boxes=json.load(open(C+'/crops/crops.json'))['boxes_x0y0x1y1']
FULL=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1]
METH={'G1':C+'/trial_G/G1','G2':C+'/trial_G/G2','GE':C+'/trial_G/GE','E':C+'/trial_E'}
import os; METH={k:v for k,v in METH.items() if os.path.exists(v+'/c5_boot_jeanshem_1x.png')}
crops=['c1_face','c2_ears_choker','c3_hand_cuff','c4_belt_navel_hem','c5_boot_jeanshem']
M=json.load(open(C+'/trial_G/measure/metrics_d_G.json'))
for cr in crops:
    x0,y0,x1,y1=boxes[cr]; O=FULL[y0:y1,x0:x1]; h,w=O.shape[:2]; labO=rgb2lab(O/255.)
    Z=labO.reshape(-1,3).astype(np.float32); cv2.setRNGSeed(0)
    _,lbl,cent=cv2.kmeans(Z,6,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,50,0.1),5,cv2.KMEANS_PP_CENTERS); lbl=lbl.reshape(h,w)
    for m,p in METH.items():
        L1=rgb2lab(cv2.imread(f'{p}/{cr}_1x.png')[:,:,::-1]/255.)
        v=[]
        for k in range(6):
            mk=lbl==k
            if mk.sum()<=20: continue
            v.append(float(deltaE_ciede2000(labO[mk].mean(0)[None],L1[mk].mean(0)[None])[0]))
        M[cr][m]['dE_of_region_means_max']=round(max(v),2)
        print(cr,m,'dE of region means, worst:',round(max(v),2))
json.dump(M,open(C+'/trial_G/measure/metrics_d_G.json','w'),indent=1)
