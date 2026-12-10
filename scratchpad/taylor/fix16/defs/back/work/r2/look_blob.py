import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
b=dl.load_rgb(T+'/fix14/back/bare_v14.png'); L=dl.luma(b.astype(float))
x0,y0,x1,y1=730,1040,940,1250
sub=L[y0:y1,x0:x1]
med=ndi.median_filter(sub,7)
# isophotes step 2 luma
q=(np.floor(med/2)%2)*40+ (med-150)*1.5
q=np.clip(q,0,255).astype(np.uint8)
im=Image.fromarray(q).resize(((x1-x0)*3,(y1-y0)*3),Image.NEAREST).convert('RGB')
d=ImageDraw.Draw(im)
for x in range(x0,x1,10):
    d.line([((x-x0)*3,0),((x-x0)*3,6 if x%50 else 14)],fill=(255,0,0))
for y in range(y0,y1,10):
    d.line([(0,(y-y0)*3),(6 if y%50 else 14,(y-y0)*3)],fill=(255,0,0))
im.save('r2/blob_iso_3x.png')
# print smoothed luma rows
for y in range(1060,1236,10):
    print(y, ' '.join(f'{int(v):3d}' for v in med[y-y0, 760-x0:910-x0:6]))
print('x:', ' '.join(f'{x:3d}' for x in range(760,910,6)))
