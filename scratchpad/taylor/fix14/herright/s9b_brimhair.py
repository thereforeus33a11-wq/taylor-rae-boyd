# s9b: clothed hair silhouette under the visor brim front (y 205-272): the outline was a hard 1-px stair-step
# with no anti-aliasing and a white halo pixel outside. Redrawn as one smooth tapered line, background outside.
import sys; sys.path.insert(0,'tools')
from lib14 import *
import reink as RK
C=load('w/s9a_C.png'); B=load('w/s9a_B.png')
ctrl=[(962.6,207),(962.4,211),(963.0,215),(964.5,220),(966.2,225),(967.7,230),(969.3,235),(970.8,240),(972.2,245),
      (973.4,250),(974.6,255),(975.8,260),(977.0,265),(978.2,270),(979.3,275)]
C2=RK.reink(np.clip(C,0,255).astype(np.uint8),ctrl,R=4,thr=120,fixed_offset=0,csig=0,width=[2.0,2.4,2.6,2.8,2.9],
            out='bg',outer_pt=(995,240),K=4,endfade=4).astype(np.float32)
save(C2,'w/s9b_C.png'); save(B,'w/s9b_B.png')
print('changed px',(np.abs(C2-C).max(-1)>2).sum())
