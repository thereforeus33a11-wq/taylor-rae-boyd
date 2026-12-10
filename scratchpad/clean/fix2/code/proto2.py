import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
f=lum(rd(FIN.format('E2_MB'))); m1=lum(rd(CL+'/master_1x/final_E2_MB_1x.png'))
c={'orig':f,'m1':m1}
for a in ['1.5','2.5','3.5']: c['aw'+a]=lum(rd(f'{FX}/work/p1_{a}_1x.png')); c['ow'+a]=lum(rd(f'{FX}/work/p1_{a}_orig.png'))
m2=lum(rd(M2.format('E2_MB'))); c['area']=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA)
for k in ['face','torso','outline/boots','hands']:
    x0,y0,x1,y1=REG[k]
    print(k, {n:bands(v[y0:y1,x0:x1])[2:] for n,v in c.items()})
