import sys, numpy as np
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
from scipy import ndimage as ndi
kind=sys.argv[1]
b=dl.load_rgb(T+f'/fix14/back/{kind}_v14.png'); fm=dl.figure_masks(b)
c=dl.load_rgb(T+f'/fix16/defs/back/{kind}_v16defs.png')
v07=dl.load_rgb(T+'/../drive_pkg/upload/02/v07/back_v7.png')
Lb=ndi.median_filter(dl.luma(b.astype(float)),3); Lc=ndi.median_filter(dl.luma(c.astype(float)),3); L7=ndi.median_filter(dl.luma(v07.astype(float)),3)
xs=[int(v) for v in sys.argv[2].split(',')]
y0,y1=int(sys.argv[3]),int(sys.argv[4])
print('y    '+'  '.join(f'x{x}:b/c/v07 ' for x in xs))
for y in range(y0,y1):
    print(y,'  '.join(f"{'T' if fm['tan'][y,x] else ('p' if fm['skin'][y,x] else '-')}{int(Lb[y,x]):3d}/{int(Lc[y,x]):3d}/{int(L7[y,x]):3d}" for x in xs))
