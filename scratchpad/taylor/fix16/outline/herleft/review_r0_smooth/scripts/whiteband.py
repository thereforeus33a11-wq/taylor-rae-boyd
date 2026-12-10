import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind=sys.argv[1]
b=np.asarray(Image.open(f'{SCR}/fix16/outline/herleft/{kind}_v16outline.png').convert('RGB')).astype(float)
sil=np.asarray(Image.open(f'{SCR}/fix16/outline/herleft/{kind}_silhouette_mask.png'))>0
L=b.mean(-1)
ink=L<90
# band zone: inside figure, within 9 px of an ink pixel
near=ndi.distance_transform_edt(~ink)<=9
R,G,B=b[...,0],b[...,1],b[...,2]
sat=b.max(-1)-b.min(-1)
whitish=(L>178)&(sat<22)&(B>=R-6)&~((np.abs(R-176)<8)&(np.abs(G-185)<8)&(np.abs(B-197)<8))
# exclude hair (very light yellow is saturated so excluded) and shirt (white very bright >225?)
cand=whitish&near&sil
cand[:453]=False
lab,n=ndi.label(cand,np.ones((3,3)))
objs=[]
for i,s in enumerate(ndi.find_objects(lab)):
    c=(lab[s]==i+1).sum()
    if c>=15:
        ys,xs=s
        meanc=b[s][lab[s]==i+1].mean(0).astype(int)
        objs.append((c,xs.start,ys.start,xs.stop-1,ys.stop-1,meanc))
for o in sorted(objs,key=lambda t:-t[0]): print(kind,'n',o[0],'box',o[1:5],'mean',o[5])
