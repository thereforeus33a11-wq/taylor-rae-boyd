from PIL import Image
import numpy as np
SRC='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
a=np.array(Image.open(SRC).convert('RGB')).astype(int)
H,W,_=a.shape
# background estimate per row from the image border columns
bg=np.median(np.concatenate([a[:,0:40],a[:,-40:]],axis=1),axis=1)  # H x 3
d=np.abs(a-bg[:,None,:]).sum(2)
m=d>40
np.save('m.npy',m)
Image.fromarray((m*255).astype(np.uint8)).resize((W//4,H//4)).save('mask_small.png')
print('bg top',bg[100],'bg bottom',bg[2400])
ys=np.where(m.any(1))[0]; print('fig y range',ys.min(),ys.max())
def row(y):
    xs=np.where(m[y])[0]
    if len(xs)==0: return None
    # segments
    segs=[];s=xs[0];p=xs[0]
    for x in xs[1:]:
        if x>p+3: segs.append((s,p)); s=x
        p=x
    segs.append((s,p)); return segs
import sys
for y in [int(v) for v in sys.argv[1:]]:
    print(y,row(y))
