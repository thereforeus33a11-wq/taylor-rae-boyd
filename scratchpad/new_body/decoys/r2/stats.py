import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/decoys/work')
from geom import fig_mask
def st(p):
    a=np.asarray(Image.open(p).convert('RGB')); g=a.astype(float).mean(2)
    m=fig_mask(a,60); inner=nd.binary_erosion(m,iterations=10)
    hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV).astype(float)
    lap=cv2.Laplacian(g,cv2.CV_64F)
    gx=cv2.Sobel(g,cv2.CV_64F,1,0);gy=cv2.Sobel(g,cv2.CV_64F,0,1);gm=np.hypot(gx,gy)
    bgm=~nd.binary_dilation(m,iterations=25)
    b=g.copy(); lo=nd.gaussian_filter(np.where(bgm,g,g[bgm].mean()),6)
    # outline profile: mean grey at distance d outside figure mask (fig_mask thr60 includes outline); use distance from mask edge inward/outward
    dout=nd.distance_transform_edt(~m); din=nd.distance_transform_edt(m)
    prof=[round(g[(din>k)&(din<=k+1)].mean(),1) for k in range(10)][::-1]+[round(g[(dout>k)&(dout<=k+1)].mean(),1) for k in range(4)]
    r=dict(sat=hsv[...,1][inner].mean(), satcol=hsv[...,1][inner&(hsv[...,2]>60)].mean(), v=hsv[...,2][inner].mean(), vstd=hsv[...,2][inner].std(),
      hi=(g[inner]>220).mean()*100, dark=(g[inner]<25).mean()*100, lap=np.abs(lap[inner]).mean(), gm95=np.percentile(gm[inner],95), gm99=np.percentile(gm[inner],99),
      bgstd=g[bgm].std(), bglo=lo[nd.binary_erosion(bgm,iterations=12)].std(), bgmean=g[bgm].mean())
    return r,prof
for p in sys.argv[1:]:
    r,prof=st(p); print(p.split('/')[-1], ' '.join(f'{k}={v:.2f}' for k,v in r.items())); print('   prof',prof)
