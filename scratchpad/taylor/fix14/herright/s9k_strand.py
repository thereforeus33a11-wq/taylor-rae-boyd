# s9k: outer hair strand in front of the face (x 980-986, y 278-346): its right outline was dashed (dark 71-101
# segments alternating with weak 157-185 ones every ~8 rows). Redrawn as one continuous thin tapered line on the
# measured centre positions, background outside; the strand's cream fill and its left outline are kept.
import sys; sys.path.insert(0,'tools')
from lib14 import *
import reink as RK
ctrl=[(980.4,278),(981.2,284),(982.0,288),(982.7,292),(983.3,296),(983.9,300),(984.3,304),(984.7,308),(985.0,312),
      (985.2,316),(985.3,320),(985.3,324),(985.3,328),(985.2,332),(985.0,336),(984.6,340),(984.0,344),(983.3,348),
      (982.5,352),(981.9,356),(981.1,360),(980.1,364),(979.0,368),(977.6,372)]
out={}
for nm in 'CB':
    I=load('w/s9j_%s.png'%nm)
    O=RK.reink(np.clip(I,0,255).astype(np.uint8),ctrl,R=3,thr=150,fixed_offset=0,csig=0,width=[1.2,1.5,1.6,1.6,1.5,1.4,1.3],
               out='bg',outer_pt=(996,330),K=3,endfade=5).astype(np.float32)
    print(nm,'changed px',(np.abs(O-I).max(-1)>2).sum())
    save(O,'w/s9k_%s.png'%nm)
