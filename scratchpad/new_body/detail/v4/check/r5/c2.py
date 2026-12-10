import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/check')
from load import *
R4a=L('detail/v4/r5/prev/T8_E1_round4.png')
L5=lab(T5)[...,0]; L8=lab(T8a)[...,0]; L7=lab(T7a)[...,0]; Lr=lab(R4a)[...,0]
ink=L5<60
for nm,Lx in [('T7',L7),('R4',Lr),('T8',L8)]:
    lt=ink&(Lx>L5+3); print(nm,'total',lt.sum(),'y>500',lt[500:].sum(), 'L5<45 &+5', (L5<45)[500:].__and__((Lx>L5+5)[500:]).sum())
lt=ink&(L8>L5+3); lt[:500]=0
ys,xs=np.nonzero(lt)
import collections
c=collections.Counter(zip(xs//40*40,ys//40*40)); print(sorted(c.items(),key=lambda t:-t[1])[:25])
print('max dL',(L8-L5)[lt].max(), 'mean',(L8-L5)[lt].mean())
# grey-level check
g5=T5.mean(-1); g8=T8a.mean(-1)
print('grey ink >3 lighter below 500', ((L5<60)&(g8>g5+3))[500:].sum())
# changed vs r4 with L5<60
ch=np.abs(T8a-R4a).max(-1)>0
print('changed & L5<60',(ch&(L5<60)).sum(),'dL range',(L8-Lr)[ch&(L5<60)].min() if (ch&(L5<60)).any() else 0,(L8-Lr)[ch&(L5<60)].max() if (ch&(L5<60)).any() else 0)
print('changed & L5<55',(ch&(L5<55)).sum())
print('changed min L8',L8[ch].min(), 'min Lr', Lr[ch].min())
