import numpy as np, sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
v=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(',')))
A=np.asarray(Image.open(f'{S}/venice_help/turnaround/final/clothed_{v}.png').convert('RGB')).astype(int)
B=np.asarray(Image.open(f'{S}/chest_flat/final/clothed_{v}.png').convert('RGB')).astype(int)
d=np.abs(A-B).max(2)
o=B.copy().astype(float)
o=o*0.6
o[d>0]=[255,255,0]; o[d>8]=[255,0,0]
im=Image.fromarray(o.clip(0,255).astype(np.uint8)).crop(box)
im=im.resize((int(im.width*1.2),int(im.height*1.2)),Image.NEAREST); im.save(f'ov_{v}.png')
