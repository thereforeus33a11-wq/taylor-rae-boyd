import sys, json
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/tools')
import numpy as np, cv2
import qgate as Q
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality/tools')
from sheet import SRC
REG={'crown_visor':(640,75,960,235),'hairL':(585,235,700,440),'hairR':(900,235,1028,440),
     'brows':(690,205,910,262),'eyes':(695,236,905,306),'nose_mouth':(760,300,850,390),'chin_neck':(735,380,865,470)}
J='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality'
def softfrac(rgb, box):
    x0,y0,x1,y1=box
    Y=Q.luma(rgb[y0-3:y1+3,x0-3:x1+3])
    gx=cv2.Sobel(Y,cv2.CV_64F,1,0,ksize=3)/8; gy=cv2.Sobel(Y,cv2.CV_64F,0,1,ksize=3)/8
    g=np.hypot(gx,gy)
    strong=cv2.dilate((g>22).astype(np.uint8),np.ones((5,5),np.uint8))>0
    soft=(g>=2.5)&(g<12)&~strong
    return float(soft[3:-3,3:-3].mean()*100)
out={}
keys=sys.argv[1].split(',')
for k in keys:
    rgb=Q.load_rgb(SRC[k]); out[k]={}
    for r,b in REG.items():
        w,l,n=Q.ink_edges(rgb,box=b,exclude_wedge=False)
        out[k][r]=dict(n=n, med=round(float(np.median(w)),3) if len(w) else None,
                       p75=round(float(np.percentile(w,75)),3) if len(w) else None,
                       p90=round(float(np.percentile(w,90)),3) if len(w) else None,
                       ink=round(float(np.median(l)),1) if len(l) else None,
                       lap=round(Q.lap_var(rgb,box=b,exclude_wedge=False),0),
                       soft=round(softfrac(rgb,b),1))
print(f"{'region':12s} "+' '.join(f'{k:>26s}' for k in keys))
for r in REG:
    print(f'{r:12s} '+' '.join(f"{str(out[k][r]['p75'])+'/'+str(out[k][r]['p90'])+' i'+str(out[k][r]['ink'])+' L'+str(int(out[k][r]['lap']))+' s'+str(out[k][r]['soft']):>26s}" for k in keys))
json.dump(out,open(J+'/qg/regions_'+'_'.join(keys)+'.json','w'),indent=1)
