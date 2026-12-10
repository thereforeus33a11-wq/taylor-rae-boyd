import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HR=SCR+'/fix16/outline/herright'
kind=sys.argv[1]
b=np.array(Image.open(f'{HR}/{kind}_v16outline.png').convert('RGB')).astype(int)
a=np.array(Image.open(f'{SCR}/fix14/herright/{kind}_v14.png').convert('RGB')).astype(int)
FL=np.array([176,185,197])
band=np.abs(b-FL).max(-1)<=10
band[:452]=False
# old pale band: light, low-sat greyish/pinkish white
mx=b.max(-1); mn=b.min(-1)
pale=(mn>175)&((mx-mn)<45)&~band
bg=np.abs(b-np.array([201,200,201])).max(-1)<=6
pale&=~bg
lab,n=ndi.label(band,structure=np.ones((3,3)))
sk=skeletonize(band)
nb=ndi.convolve(sk.astype(int),np.ones((3,3)),mode='constant')-sk
ends=np.argwhere(sk&(nb==1))
dist=ndi.distance_transform_edt(band)
out=[]
for y,x in ends:
    w=2*dist[y,x]
    # width a bit back along the skeleton: max dist in 3px radius
    y0,y1,x0,x1=max(0,y-3),y+4,max(0,x-3),x+4
    wmax=2*dist[y0:y1,x0:x1].max()
    # pale pixels near
    Y0,Y1,X0,X1=max(0,y-6),y+7,max(0,x-6),x+7
    npale=pale[Y0:Y1,X0:X1].sum()
    out.append((y,x,round(w,1),round(wmax,1),int(npale),lab[y,x]))
print(kind,'band comps',n,'ends',len(ends))
for o in sorted(out,key=lambda t:t[0]):
    print('end y=%d x=%d w_end=%.1f wmax3=%.1f pale_near=%d comp=%d'%o)
