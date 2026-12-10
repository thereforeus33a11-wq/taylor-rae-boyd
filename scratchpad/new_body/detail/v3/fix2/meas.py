import numpy as np, sys; from PIL import Image
from skimage.color import rgb2lab
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
ld=lambda p: np.array(Image.open(p).convert('RGB')).astype(np.float32)
T=ld(D+'../tall5/T5.png'); A=ld(D+'cand_A.png'); O=ld(D+'v3/cand_A3.png'); R1=ld(D+'v3/fix2/cand_A3_r1.png')
d=np.abs(O-R1).max(2)>0; ys,xs=np.nonzero(d); print('changed vs r1',d.sum(), xs.min(),xs.max(),ys.min(),ys.max())
print('changed vs A', (np.abs(O-A).max(2)>0).sum())
def L(X): return rgb2lab(X/255.)[...,0]
for nm,(x0,y0,x1,y1) in dict(wL=(320,1230,365,1275),wR=(1515,1240,1565,1280),k1=(1688,1302,1702,1312),k2=(1652,1294,1666,1304),k3=(1616,1297,1630,1307),k4=(207,1293,220,1305),k5=(245,1292,258,1302)).items():
    a=A[y0:y1,x0:x1]; o=O[y0:y1,x0:x1]; dl=L(a)-L(o); m=dl.max()
    core=dl>0.6*m; rb=(o[...,0]-o[...,2])[core].mean()
    print(nm,'maxdL %.1f'%m,'coreRB %.0f'%rb,'npx',(np.abs(a-o).max(2)>0).sum())
print([tuple(O[1149,x].astype(int)) for x in range(758,768)])
