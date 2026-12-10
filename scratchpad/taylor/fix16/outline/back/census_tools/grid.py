import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools')
from tiles import *
xs=[395,615,835,1005]
ys=[20,310,600,890,1180,1470,1760,2050,2100]
ys=[20,310,600,890,1180,1470,1760,2100]
ims={v:Image.open(B+v+'_v14.png').convert('RGB') for v in ['clothed','bare']}
import numpy as np
A={v:np.asarray(ims[v]).astype(int) for v in ims}
diff=np.abs(A['clothed']-A['bare']).sum(2)>12
bg=np.array([203,202,202])
lst=[]
for r,y0 in enumerate(ys):
    for c,x0 in enumerate(xs):
        sub=A['clothed'][y0:y0+340,x0:x0+260]
        fig=(np.abs(sub-bg).sum(2)>18).mean()
        subb=A['bare'][y0:y0+340,x0:x0+260]
        figb=(np.abs(subb-bg).sum(2)>18).mean()
        dif=diff[y0:y0+340,x0:x0+260].sum()
        lst.append((r,c,x0,y0,fig,figb,dif))
        print(r,c,x0,y0,'fig %.2f %.2f'%(fig,figb),'diff',dif)
# build sheets: clothed all tiles (fig>0.005), 4 per sheet; bare only where diff>0
for v in ['clothed','bare']:
    T=[]
    for (r,c,x0,y0,fig,figb,dif) in lst:
        f=fig if v=='clothed' else figb
        if f<0.003: continue
        if v=='bare' and dif==0: continue
        T.append(tile(ims[v],x0,y0,260,340,2,label='%s r%dc%d'%(v,r,c)))
    for k in range(0,len(T),4):
        sheet(T[k:k+4],2,O+'grid_%s_%02d.png'%(v,k//4))
    print(v,len(T),'tiles')
