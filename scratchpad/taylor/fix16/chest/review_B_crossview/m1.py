import numpy as np
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
L=lambda p: np.asarray(Image.open(R+p).convert('RGB')).astype(float)
nb=L('fix16/chest/B/bare_v16chest.png'); nc=L('fix16/chest/B/clothed_v16chest.png')
ob=L('fix14/front/bare_v14.png'); oc=L('fix14/front/clothed_v14.png')
sb=L('fix14/herleft/bare_v14.png'); sc=L('fix14/herleft/clothed_v14.png')
rb=L('fix14/herright/bare_v14.png'); rc=L('fix14/herright/clothed_v14.png')
lum=lambda a: a@[0.299,0.587,0.114]
print('herright == mirror herleft? bare', np.abs(rb[:,::-1]-sb).max(), 'clothed', np.abs(rc[:,::-1]-sc).max())
# symmetry of new
for nm,a in [('nb',nb),('nc',nc)]:
    sub=a[500:680, 640:961]
    m=sub[:, ::-1]
    print(nm,'mirror diff about 800.5 (x640..960):', np.abs(sub-m).max(), (np.abs(sub-m).sum(2)>30).sum())
# ink lower contour: dark pixels (lum<60) per column in rows 590-670
for nm,a in [('v14b',ob),('newb',nb),('v14c',oc),('newc',nc)]:
    Y=lum(a)
    lows=[]
    for x in range(650,800):
        col=Y[585:672,x]; ys=np.where(col<70)[0]
        if len(ys): lows.append((x, 585+ys.max()))
    xs=np.array(lows)
    i=xs[:,1].argmax()
    print(nm,'lowest dark px', xs[i], ' ink at x=700,720,740,760,780:', [ (x, [585+y for y in np.where(Y[585:672,x]<70)[0]]) for x in (700,709,720,740,760,775,780,783)])
