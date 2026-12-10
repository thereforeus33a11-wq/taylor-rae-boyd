# Mouth study measurements on T8_E2 (== T5 inside the mouth box). Writes measure/measure.json
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S=sys.argv[1]; OUT=sys.argv[2]
c=np.array(Image.open(S+'/new_body/detail/v4/T8_E2.png').convert('RGB')).astype(float)
t5=np.array(Image.open(S+'/new_body/tall5/T5.png').convert('RGB')).astype(float)
L=c.mean(2)
res={}
# 1. line centre path: darkness-weighted centroid within +-2 of the topmost strong dark run (the line, not fang walls)
path={}
for x in range(910,994):
    col=L[424:448,x]
    # local skin above the line
    sk=np.median(L[418:426,x])
    dk=sk-col
    # find first row (from top) where darkness > 35% of max darkness in col window
    if dk.max()<12: continue
    thr=max(12,0.35*dk.max())
    idx=np.where(dk>thr)[0]
    y0=idx[0]
    # take contiguous run starting y0, max 4 rows
    run=[y0]
    for k in range(y0+1,min(y0+4,len(col))):
        if dk[k]>thr: run.append(k)
        else: break
    w=np.array([max(dk[k],0) for k in run]); ys=np.array(run)+424
    path[x]=dict(y=round(float((w*ys).sum()/w.sum()),2),minL=int(col[run].min()),skin=int(sk),run=len(run))
res['line_path']=path
# 2. fang masks: dark outline + enclosed fill under the line, by box
def fang(box):
    x0,y0,x1,y1=box
    sub=L[y0:y1,x0:x1]
    sk=np.percentile(sub,90)
    dark=sub<sk-45
    # remove line rows above fang: keep everything; fill holes after closing
    cl=ndi.binary_closing(dark,iterations=1)
    filled=ndi.binary_fill_holes(cl)
    lab,n=ndi.label(filled); sizes=ndi.sum(filled,lab,range(1,n+1)); keep=lab==(np.argmax(sizes)+1)
    keep=ndi.binary_fill_holes(keep)
    ys,xs=np.where(keep)
    return keep,(int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+x0),int(ys.max()+y0))
fl,flb=fang((910,436,936,462)); fr,frb=fang((968,428,994,455))
res['fang_left_bbox']=flb; res['fang_right_bbox']=frb
# tip = lowest dark pixel
for name,(m,box0) in {'left':(fl,(910,436)),'right':(fr,(968,428))}.items():
    ys,xs=np.where(m); i=ys.argmax(); res['fang_%s_tip'%name]=(int(xs[i]+box0[0]),int(ys[i]+box0[1])); res['fang_%s_px'%name]=int(m.sum())
np.save(OUT+'/fang_left_mask.npy',fl); np.save(OUT+'/fang_right_mask.npy',fr)
# 3. chin/jaw outline core: per column, darkest pixel in y 455-497 where L<80 first from top
chin={}
for x in range(900,1006):
    col=L[452:498,x]; idx=np.where(col<90)[0]
    if len(idx): chin[x]=int(idx[0]+452)
res['chin_outline_top']=chin
# 4. head axis from iris centres (BUILD_EYES3 measure table)
res['iris_centres']={'his_left':[1002.0,339.0],'his_right':[898.5,348.0]}
s=(339-348)/(1002-898.5); res['eye_axis_slope']=round(s,4)
# 5. T5 equality in box
box=(900,408,1004,468)
res['T8_vs_T5_diff_px_in_900-1003x408-467']=int((np.abs(c-t5).sum(2)>0)[408:468,900:1004].sum())
json.dump(res,open(OUT+'/measure.json','w'),indent=1)
print(json.dumps({k:v for k,v in res.items() if k not in('line_path','chin_outline_top')},indent=1))
print('line path:',' '.join('%d:%.1f'%(x,v['y']) for x,v in path.items()))
print('chin top:',' '.join('%d:%d'%(x,v) for x,v in chin.items() if x%4==0))
