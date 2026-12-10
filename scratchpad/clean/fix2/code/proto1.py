import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
f=rd(FIN.format('E2_MB')); m2=rd(M2.format('E2_MB'))
L=lum(f)
d=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA)
print('orig', {k:width(lum(f),1,b) for k,b in REG.items()})
print('area(m2)', {k:width(lum(d),1,b) for k,b in REG.items()})
for a,cap in [(1.5,0.8),(2.5,1.0),(3.5,1.2)]:
    dx,dy=steep_field(L,alpha=a,cap=cap)
    w1=warp(f,dx,dy)
    dx2=cv2.resize(dx,(3872,5806),interpolation=cv2.INTER_LINEAR)*2; dy2=cv2.resize(dy,(3872,5806),interpolation=cv2.INTER_LINEAR)*2
    w2=warp(m2,dx2,dy2); dd=cv2.resize(w2,(1936,2903),interpolation=cv2.INTER_AREA)
    print(a,cap,'warp(orig)',{k:width(lum(w1),1,b) for k,b in REG.items()})
    print(a,cap,'area(warp(m2))',{k:width(lum(dd),1,b) for k,b in REG.items()}, 'm2w', width(lum(w2),2,REG['face']))
    wr(f'{FX}/work/p1_{a}_1x.png',dd); wr(f'{FX}/work/p1_{a}_orig.png',w1)
