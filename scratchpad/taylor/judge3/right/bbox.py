from PIL import Image
import numpy as np, glob, os
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
for f in sorted(glob.glob(d+'n21right__*.png'))+['/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v3/FRONT_N21.png']:
    im=np.array(Image.open(f).convert('RGB')).astype(int)
    bg=im[5,5]
    diff=np.abs(im-bg).sum(2)>40
    ys,xs=np.where(diff)
    print(os.path.basename(f), 'bg',bg, 'bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max(), 'h',ys.max()-ys.min())
