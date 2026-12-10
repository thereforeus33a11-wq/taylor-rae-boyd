import sys; sys.path.insert(0,"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/og_check")
import numpy as np, json
from scipy import ndimage as ndi
from fk3 import analyse, load
from dotsz import dotstats, summarize
f='f0e82b9e-image.png'; box=(1950,1450,2459,2230); x0,y0,x1,y1=box
A=analyse(f,box)
c=A['img']; R,G,B=c[...,0],c[...,1],c[...,2]
grm=ndi.median_filter(G/np.maximum(R,1),size=15)
skin=A['skin']
pale=ndi.binary_opening(skin&(grm>0.765),structure=np.ones((7,7)))
tan=ndi.binary_opening(skin&(grm<0.745),structure=np.ones((7,7)))
# exclude censor bars / tentacle / text
excl=ndi.binary_dilation(((R+G+B)<150)|(G>R)|(B>R),iterations=15)
dtan=ndi.distance_transform_edt(~tan)
valid=A['valid']&~excl
my,mx=A['mins']; my=my-y0; mx=mx-x0
print('pale frac',pale.mean(),'tan frac',tan.mean())
for a,b in [(0,20),(20,40),(40,80),(80,150),(150,250),(250,600)]:
    m=valid&pale&(dtan>=a)&(dtan<b)
    if m.sum()<500: continue
    k=m[my,mx]
    print('pale, dist from tan %3d-%3d: area %6d  dots/2500 %.2f  coverage %.2f%%'%(a,b,m.sum(),k.sum()/m.sum()*2500,A['good'][m].mean()*100))
m=valid&tan
print('tan region: dots/2500 %.2f cov %.2f%%'%(m[my,mx].sum()/m.sum()*2500,A['good'][m].mean()*100))
# x distribution of far-pale dots
m=valid&pale&(dtan>=80)
k=m[my,mx]
print('far-pale dots by x (100px bins):',[(xb,int(((mx[k]+x0>=xb)&(mx[k]+x0<xb+100)).sum()), int((m[:, xb-x0:xb-x0+100]).sum())) for xb in range(1950,2459,100)])
d,_=dotstats(f,box,region_mask=valid&pale&(dtan>=80),win=20); summarize('p3 covered pale (>=80 from tan)',d)
d2,_=dotstats(f,box,region_mask=valid&pale&(dtan<80),win=20); summarize('p3 pale near tan (<80)',d2)
json.dump([dict(x=float(o['x']),y=float(o['y']),diam=float(o['d'])) for o in d+d2],open('dots_p3mr.json','w'))
np.save('p3mr_pale.npy',pale); np.save('p3mr_dtan.npy',dtan)
