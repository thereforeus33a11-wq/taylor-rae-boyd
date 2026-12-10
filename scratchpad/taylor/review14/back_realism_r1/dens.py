import json, numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
b=np.array(Image.open(S+'/fix14/back/work/bare_clean.png').convert('RGB')).astype(int)
c=np.array(Image.open(S+'/fix14/back/work/clothed_clean.png').convert('RGB')).astype(int)
H,W,_=b.shape
# pale: in buttock box, G high
pale=((b[...,1]>=160)&(b[...,0]>200)&(b[...,0]-b[...,1]<52)).astype(np.uint8)
tan=((b[...,0]-b[...,1]>=55)&(b[...,0]>150)).astype(np.uint8)
skin_c=(np.abs(c-b).sum(-1)<20)
box=np.zeros_like(pale); box[1000:1260,580:1090]=1
pale&=box; tan&=box
dpale=cv2.distanceTransform(1-pale,cv2.DIST_L2,5)  # distance to pale (for tan px)
dtan=cv2.distanceTransform(1-tan,cv2.DIST_L2,5)
d=json.load(open(S+'/fix14/back/work/freckles_dots.json'))
for k in ['butt_herleft','butt_herright']:
  pts=d[k]
  sd=[]
  for p in pts:
    x,y=int(round(p['x'])),int(round(p['y']))
    if tan[y,x]: sd.append(-dpale[y,x])
    elif pale[y,x]: sd.append(dtan[y,x])
    else: sd.append(np.nan)
  sd=np.array(sd)
  print(k,'n',len(pts),'nan',np.isnan(sd).sum())
  hist,edges=np.histogram(sd[~np.isnan(sd)],bins=np.arange(-80,200,10))
  # area per bin
  area=[]
  for lo,hi in zip(edges[:-1],edges[1:]):
    if hi<=0: m=(tan==1)&(-dpale>=lo)&(-dpale<hi)
    else: m=(pale==1)&(dtan>=lo)&(dtan<hi)
    # restrict to half
    if k=='butt_herleft': m[:, 825:]=False
    else: m[:, :825]=False
    area.append(m.sum())
  for lo,h,a in zip(edges[:-1],hist,area):
    print('  %5d..%5d  n=%4d area=%6d dens/2500=%.1f'%(lo,lo+10,h,a,2500*h/max(a,1)))
