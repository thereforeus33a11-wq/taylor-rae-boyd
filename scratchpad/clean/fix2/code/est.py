import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from fix_metal import *
fin = rd(FIN.format('E2_MB'))
for names,box,T,sense in [(['navel ring (T2)','navel ring bead (T2)','navel top ball (T2)'],(880,1040,1010,1172),150,-1),
    (['cuff side spike L (A1)','cuff cone stud 1 (A1)','cuff dome (A1)','cuff cone stud 2 (A1)','cuff side spike R (A1)'],(290,1140,480,1280),85,1)]:
    x0,y0,x1,y1=box; H,W=2*(y1-y0),2*(x1-x0)
    b=cv2.resize(fin[y0-4:y1+4,x0-4:x1+4],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)[8:-8,8:-8]; Lb=lum(b)
    for it in items(names):
        ag=item_alpha(it,H,W,x0,y0)
        print(it['name'], 'level',edge_offsets(ag,Lb,T,sense,classes_for(it,x0,y0)), 'grad',edge_offsets(ag,cv2.GaussianBlur(Lb,(0,0),0.7),T,sense,classes_for(it,x0,y0),mode='grad'))
